"""Views specific to speed.pypy.org."""
import logging

from django.conf import settings
from django.shortcuts import render
from django.views.decorators.clickjacking import xframe_options_exempt
from django.views.decorators.http import require_GET

from codespeed.models import Executable, Project
from codespeed.views import HomeView

logger = logging.getLogger(__name__)

# (source, label) of the benchmark suites graphed side by side on the home page
HOME_SOURCES = [('legacy', 'Legacy'), ('pyperformance', 'pyperformance')]


class PyPyHomeView(HomeView):

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['sources'] = HOME_SOURCES
        return context


@require_GET
@xframe_options_exempt
def embed_comparison(request):
    """Frame-exempt page rendering only the baseline-comparison
    for embedding on pypy.org"""
    source = request.GET.get('source', 'legacy')
    if source not in ('legacy', 'pyperformance'):
        source = 'legacy'
    context = {'source': source}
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
