from datetime import date, datetime, time, timedelta, timezone

from django.conf import settings
from django.core.exceptions import ObjectDoesNotExist
from django.shortcuts import get_object_or_404

from codespeed.models import (
    Executable, Revision, Project, Branch,
    Environment, Benchmark, Result)


def parse_benchmark_ident(ben):
    """Split a '<name>.<source>' (or bare '<name>') into (name, source).

    If the suffix isn't a known source (e.g. a bare name that itself
    contains a dot, like 'base16_large.pyperf'), look up the source by
    name: if it uniquely identifies a benchmark, use that source, else
    fall back to 'classic'.
    """
    name, _, suffix = ben.rpartition('.')
    suffix = Benchmark.normalize_source(suffix)
    if name and suffix in dict(Benchmark.S_TYPES):
        return name, suffix
    sources = list(
        Benchmark.objects.filter(name=ben).values_list('source', flat=True))
    if len(sources) == 1:
        return ben, sources[0]
    return ben, 'classic'


def split_environments(enviros):
    """Split environments into ``(active, historical)`` lists."""
    active, historical = [], []
    for env in enviros:
        (active if env.active else historical).append(env)
    return active, historical


def get_default_environment(enviros, data, multi=False):
    """Returns the default environment. Preference level is:
        * Present in URL parameters (permalinks)
        * Value in settings.py
        * Active environments, the first one unless ``multi``
        * All environments, if none of them is active

    """
    defaultenviros = []
    # Use permalink values
    if 'env' in data:
        for env_value in data['env'].split(","):
            # Report links use the name, other permalinks the id
            try:
                env_id = int(env_value)
            except ValueError:
                env_id = None
            for env in enviros:
                if env.id == env_id or env.name == env_value:
                    defaultenviros.append(env)
                    break
            if not multi:
                break
    # Use settings.py value
    if not defaultenviros and not multi:
        if (hasattr(settings, 'DEF_ENVIRONMENT') and
                settings.DEF_ENVIRONMENT is not None):
            for env in enviros:
                if settings.DEF_ENVIRONMENT == env.name:
                    defaultenviros.append(env)
                    break
    # Last fallback: historical environments are only a default when there
    # is nothing else
    if not defaultenviros:
        defaultenviros = split_environments(enviros)[0] or list(enviros)
    if multi:
        return defaultenviros
    else:
        return [defaultenviros[0],]


def getbaselineexecutables(include_tags=None):
    """
    :param include_tags: A list of tags to include in the result. If set to
                         None,, it will include all the available tags.
    :type include_tags: ``list``
    """
    baseline = [{
        'key': "none",
        'name': "None",
        'executable': "none",
        'revision': "none",
    }]
    executables = Executable.objects.select_related('project')

    if include_tags is not None:
        revs = Revision.objects.filter(tag__in=include_tags)
    else:
        revs = Revision.objects.exclude(tag="")

    revs = revs.select_related('branch__project')

    for rev in revs:
        # Add executables that correspond to each tagged revision.
        for exe in [e for e in executables if e.project == rev.branch.project]:
            exestring = get_sanitized_executable_name_for_timeline_view(exe)
            name = exestring + " " + rev.tag
            key = str(exe.id) + ":" + str(rev.id)
            baseline.append({
                'key': key,
                'executable': exe,
                'revision': rev,
                'name': name,
            })
    # move default to first place
    if hasattr(settings, 'DEF_BASELINES') and settings.DEF_BASELINES is not None:
        try:
            exename = settings.DEF_BASELINES[0]['executable']
            commitid = settings.DEF_BASELINES[0]['revision']
            for base in baseline:
                if base['key'] == "none":
                    continue
                if (base['executable'].name == exename and
                        (base['revision'].commitid == commitid or
                         base['revision'].tag == commitid)):
                    baseline.remove(base)
                    baseline.insert(1, base)
                    break
        except KeyError:
            # TODO: write to server logs
            # error in settings.DEF_BASELINE
            pass
    return baseline


def getdefaultexecutable():
    default = None
    if (hasattr(settings, 'DEF_EXECUTABLES') and
            settings.DEF_EXECUTABLES is not None):
        try:
            def_name = settings.DEF_EXECUTABLES[0]['name']
            def_project = Project.objects.get(
                name=settings.DEF_EXECUTABLES[0]['project'])
            default = Executable.objects.get(name=def_name, project=def_project)
        except Executable.DoesNotExist:
            pass
    if default is None:
        execquery = Executable.objects.filter(project__track=True)
        if len(execquery):
            default = execquery[0]

    return default


def getcomparisonexes():
    comparison_commit_tags = getattr(settings, 'COMPARISON_COMMIT_TAGS', None)

    all_executables = {}
    exekeys = []
    baselines = getbaselineexecutables(include_tags=comparison_commit_tags)

    for proj in Project.objects.all():
        executables = []
        executablekeys = []
        # add all tagged revs for any project
        for exe in baselines:
            if exe['key'] != "none" and exe['executable'].project == proj:
                executablekeys.append(exe['key'])
                executables.append(exe)

        # add latest revs of the project
        branches = Branch.objects.filter(project=proj, display_on_comparison_page=True)
        for branch in branches:
            try:
                rev = Revision.objects.filter(branch=branch).latest('date')
            except Revision.DoesNotExist:
                continue
            # Now only append when tag == "",
            # because we already added tagged revisions
            if rev.tag == "":
                for exe in Executable.objects.filter(project=proj):
                    exestring = get_sanitized_executable_name_for_comparison_view(exe)
                    name = exestring + " latest"
                    if branch.name != proj.default_branch:
                        name += " in branch '" + branch.name + "'"
                    key = str(exe.id) + ":L:" + branch.name
                    executablekeys.append(key)
                    executables.append({
                        'key': key,
                        'executable': exe,
                        'revision': rev,
                        'name': name,
                    })
        all_executables[proj] = executables
        exekeys += executablekeys
    return all_executables, exekeys


def get_benchmark_results(data):
    environment = Environment.objects.get(name=data['env'])
    project = Project.objects.get(name=data['proj'])
    executable = Executable.objects.get(name=data['exe'], project=project)
    branch = Branch.objects.get(name=data['branch'], project=project)
    ben_name, ben_source = parse_benchmark_ident(data['ben'])
    benchmark = Benchmark.objects.get(name=ben_name, source=ben_source)

    number_of_revs = int(data.get('revs', 10))

    baseline_commit_name = (data['base_commit'] if 'base_commit' in data
                            else None)
    relative_results = (
        ('relative' in data and data['relative'] in ['1', 'yes']) or
        baseline_commit_name is not None)

    result_query = Result.objects.filter(
        benchmark=benchmark
    ).filter(
        environment=environment
    ).filter(
        executable=executable
    ).filter(
        revision__project=project
    ).filter(
        revision__branch=branch
    ).select_related(
        "revision"
    ).order_by('-date')[:number_of_revs]

    if len(result_query) == 0:
        raise ObjectDoesNotExist("No results were found!")

    result_list = [item for item in result_query]
    result_list.reverse()

    if relative_results:
        ref_value = result_list[0].value

    if baseline_commit_name is not None:
        baseline_env = environment
        baseline_proj = project
        baseline_exe = executable
        baseline_branch = branch

        if 'base_env' in data:
            baseline_env = Environment.objects.get(name=data['base_env'])
        if 'base_proj' in data:
            baseline_proj = Project.objects.get(name=data['base_proj'])
        if 'base_exe' in data:
            baseline_exe = Executable.objects.get(name=data['base_exe'],
                                                  project=baseline_proj)
        if 'base_branch' in data:
            baseline_branch = Branch.objects.get(name=data['base_branch'],
                                                 project=baseline_proj)

        base_data = Result.objects.get(
                                benchmark=benchmark,
                                environment=baseline_env,
                                executable=baseline_exe,
                                revision__project=baseline_proj,
                                revision__branch=baseline_branch,
                                revision__commitid=baseline_commit_name)

        ref_value = base_data.value

    if relative_results:
        for element in result_list:
            element.value = (100 * (element.value - ref_value)) / ref_value

    return {
            'environment': environment,
            'project': project,
            'executable': executable,
            'branch': branch,
            'benchmark': benchmark,
            'results': result_list,
            'relative': relative_results,
           }


def get_num_revs_and_benchmarks(data):
    if data.get('ben') == 'grid':
        benchmarks = Benchmark.objects.all().order_by('name')
        number_of_revs = 15
    elif data.get('ben', '') in ('', 'show_none'):
        benchmarks = []
        number_of_revs = int(data.get('revs', 10))
    else:
        ben_name, ben_source = parse_benchmark_ident(data['ben'])
        benchmarks = [get_object_or_404(
            Benchmark, name=ben_name, source=ben_source)]
        number_of_revs = int(data.get('revs', 10))
    return number_of_revs, benchmarks


# Results per series when a 'from' date lifts the "last N results" limit
TIMELINE_MAX_RANGE_RESULTS = 400


def get_date_range(data):
    """Returns the (start, end) datetimes of the 'from' and 'to' dates
    (YYYY-MM-DD, both inclusive) in the request. `end` is exclusive; a
    missing or malformed date gives None for that bound.

    Days are UTC days, as the timeline labels its points with UTC dates.
    """
    bounds = []
    for key, offset in (('from', 0), ('to', 1)):
        try:
            day = date.fromisoformat(data.get(key, ''))
            bound = datetime.combine(day + timedelta(days=offset), time.min)
        except (ValueError, OverflowError):
            bounds.append(None)
            continue
        if settings.USE_TZ:
            bound = bound.replace(tzinfo=timezone.utc)
        bounds.append(bound)
    return tuple(bounds)


def get_stats_with_defaults(res):
    val_min = ""
    if res.val_min is not None:
        val_min = res.val_min
    val_max = ""
    if res.val_max is not None:
        val_max = res.val_max
    q1 = ""
    if res.q1 is not None:
        q1 = res.q1
    q3 = ""
    if res.q3 is not None:
        q3 = res.q3
    return q1, q3, val_max, val_min


def get_sanitized_executable_name_for_timeline_view(executable):
    """
    Return sanitized executable name which is used in the sidebar in the
    Timeline and Changes view.

    If the name is longer than settings.TIMELINE_EXECUTABLE_NAME_MAX_LEN,
    the name will be truncated to that length and "..." appended to it.

    :param executable: Executable object.
    :type executable: :class:``codespeed.models.Executable``

    :return: ``str``
    """
    maxlen = getattr(settings, 'TIMELINE_EXECUTABLE_NAME_MAX_LEN', 20)

    exestring = str(executable)
    if len(exestring) > maxlen:
        exestring = str(executable)[0:maxlen] + "..."

    return exestring


def get_sanitized_executable_name_for_comparison_view(executable):
    """
    Return sanitized executable name which is used in the sidebar in the
    comparison view.

    If the name is longer than settings.COMPARISON_EXECUTABLE_NAME_MAX_LEN,
    the name will be truncated to that length and "..." appended to it.

    :param executable: Executable object.
    :type executable: :class:``codespeed.models.Executable``

    :return: ``str``
    """
    maxlen = getattr(settings, 'COMPARISON_EXECUTABLE_NAME_MAX_LEN', 22)

    exestring = str(executable)
    if len(exestring) > maxlen:
        exestring = str(executable)[0:maxlen] + "..."

    return exestring
