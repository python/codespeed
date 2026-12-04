"""Views specific to speed.pypy.org."""
import logging
from urllib.parse import urlencode

from django.conf import settings
from django.shortcuts import render
from django.urls import reverse
from django.views.decorators.clickjacking import xframe_options_exempt
from django.views.decorators.http import require_GET

from codespeed.models import Environment, Executable, Project, Revision
from codespeed.views import HomeView

logger = logging.getLogger(__name__)

# (source, label) of the benchmark suites graphed side by side on the home page
HOME_SOURCES = [('legacy', 'Legacy'), ('pyperformance', 'pyperformance')]


def full_results_url(request, source):
    """Absolute comparison-page link showing every `source` benchmark for the
    latest default executable against the first baseline, or None."""
    try:
        def_project = Project.objects.get(name=settings.DEF_EXECUTABLES[0]['project'])
        default_exe = Executable.objects.get(
            name=settings.DEF_EXECUTABLES[0]['name'], project=def_project)
        baseline_exe = Executable.objects.get(name=settings.DEF_BASELINES[0]['executable'])
        baseline_rev = Revision.objects.filter(
            branch__project=baseline_exe.project,
            tag=settings.DEF_BASELINES[0]['revision']).first()
        if baseline_rev is None:
            return None
        baseline_key = '%d:%d' % (baseline_exe.id, baseline_rev.id)
        query = {
            'exe': '%d:L:%s,%s' % (default_exe.id, def_project.default_branch, baseline_key),
            'ben': source,
            'hor': 'true',
            'bas': baseline_key,
            'chart': 'normal bars',
        }
        if settings.DEF_ENVIRONMENT:
            query['env'] = Environment.objects.get(name=settings.DEF_ENVIRONMENT).id
    except Exception as e:
        logger.error('full_results_url: %s', e)
        return None
    return request.build_absolute_uri(
        reverse('comparison') + '?' + urlencode(query, safe=':,'))


class PyPyHomeView(HomeView):

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sources'] = [(source, label, full_results_url(self.request, source))
                              for source, label in HOME_SOURCES]
        return context


@require_GET
@xframe_options_exempt
def embed_comparison(request):
    """Frame-exempt page rendering only the baseline-comparison
    for embedding on pypy.org"""
    source = request.GET.get('source', 'legacy')
    if source not in ('legacy', 'pyperformance'):
        source = 'legacy'
    context = {'source': source, 'full_results_url': full_results_url(request, source)}
    try:
        context['baseline'] = Executable.objects.get(
            name=settings.DEF_BASELINES[0]['executable'])
        def_name = settings.DEF_EXECUTABLES[0]['name']
        def_project = Project.objects.get(name=settings.DEF_EXECUTABLES[0]['project'])
        context['default_exe'] = Executable.objects.get(
            name=def_name, project=def_project)
    except Exception as e:
        logger.error('embed_comparison: %s', e)
    return render(request, 'embed_comparison.html', context)
