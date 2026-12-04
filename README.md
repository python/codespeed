# Codespeed
[![Tests](https://github.com/python/codespeed/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/python/codespeed/actions/workflows/test.yml)

Codespeed is a web application to monitor and analyze the performance of your code.

This started as a fork of [tobami/codespeed](https://github.com/tobami/codespeed),
however it is now developed independently here, and has different requirements. 
The `codespeed` Django app is still generic and could possibly be used for other
projects. `speed_python` and `speed_pypy` hold what is specific to the two sites.

For an overview of some application concepts see the original project's
[wiki page](https://github.com/tobami/codespeed/wiki/Overview).

## Installation

You will need Python 3.10 or newer.

Clone this repository and install the dependencies:

    git clone https://github.com/python/codespeed.git
    cd codespeed
    python -m venv .venv
    . .venv/bin/activate
    pip install -r requirements.txt

This repository serves two sites: `speed_python` (speed.python.org) and
`speed_pypy` (speed.pypy.org). Both are ordinary Django projects, and both
keep their deployment specific settings in a `local_settings.py` that is not
tracked by Git. Create one from the example in the site package:

    cp speed_python/local_settings.py.example speed_python/local_settings.py

Then open it and replace the `SECRET_KEY` placeholder with a fresh key:

    python -c "from django.core.management.utils import get_random_secret_key as k; print(k())"

If you want version control integration, there are additional requirements:

* Subversion needs pysvn: `python-svn`
* Mercurial needs the package `mercurial` to clone the repo locally
* git needs the `git` package to clone the repo
* Github needs no local clone, and no extra package

**Note**: For git or mercurial repos, the first time the changes view is accessed,
Codespeed will try to clone the repo, which depending on the size of the project
can take a long time. Please be patient.

* The repository holds two Django site packages, `speed_python` and `speed_pypy`.
  `<site>` below stands for the one you are working with. It is configured by
  editing `<site>/settings.py`.
* For simplicity, you can use the default sqlite configuration, which will save
  the data to a database named `data.db`
* Create the DB by typing from the root directory:

        python manage.py migrate

* Create an admin user:

        python manage.py createsuperuser

* For testing purposes, you can now start the development server:

        python manage.py runserver 8000

The codespeed installation can now be accessed by navigating to `http://localhost:8000/`.

**Note**: for production, you should configure a real server like Apache or nginx (refer to the [Django docs](http://docs.djangoproject.com/en/dev/howto/deployment/)). You should also
set `DEBUG = False` and `ALLOWED_HOSTS` in `<site>/local_settings.py`.
Example nginx and supervisor configurations live in `speed_python/deploy`.

### Running the tests

The test suite uses its own site-independent settings module:

        python manage.py test codespeed speed_python speed_pypy --settings=codespeed.tests.settings

## Codespeed configuration

### Using the provided test data

If you want to test drive Codespeed, you can use the testdata.json fixtures to have a working data set to browse.

* From the root directory, type:

        ./manage.py loaddata codespeed/fixtures/testdata.json

### Starting from scratch

Before you can start saving (and displaying) data, you need to first create an
environment and define a default project.

* Go to `http://localhost:8000/admin/codespeed/environment/`
  and create an environment.
* Go to `http://localhost:8000/admin/codespeed/project/`
  and create a project.

An environment that no longer receives results can be marked as historical
by unticking its "Active" field in the admin. Historical environments keep
their data and permalinks, but are listed in a folded "Historical" group in
the Changes, Timeline and Comparison views and are not selected by default.

Check the field "Track changes" and, in case you want version control
integration, configure the relevant fields.

**Note**: Only executables associated to projects with a checked "track changes"
field will be shown in the Changes and Timeline views.

**Note**: Git and Mercurial need to locally clone the repository. That means that your `<site>/repos` directory will need to be owned by the server. In the case of a typical Apache installation, you'll need to type `sudo chown www-data:www-data <site>/repos`

## Hacking on speed.python.org vs speed.pypy.org

This repo serves both speed.python.org and speed.pypy.org. It decides which
data model and UI specializations to show by default by the location of a 
`*/local_settings.py` file in either `./speed_python` or `./speed_pypy`. If
neither or both exist, it will choose `speed.python.org`. The default can also
be overridden by using the `--settings speed_pypy` command line option.

## Saving data

Data is saved POSTing to `http://localhost:8000/result/add/`.

You can use the script `tools/save_single_result.py` as a guide.
When saving large quantities of data, it is recommended to use the JSON API instead:
    `http://localhost:8000/result/add/json/`

An example script is located at `tools/save_multiple_results.py`

**Note**: If the given executable, benchmark, project, or
revision do not yet exist, they will be automatically created, together with the
actual result entry. The only model which won't be created automatically is the
environment. It must always exist or the data won't be saved (that is the reason
it is described as a necessary step in the previous "Codespeed configuration"
section).

## Further customization

### Custom Settings

You may override any of the default settings by setting them in
`<site>/settings.py` (or, for values that differ per deployment, in
`<site>/local_settings.py`). It is strongly recommended that you only override the
settings you need by importing the default settings and replacing only the
values needed for your customizations:

    from codespeed.settings import *

    DEF_ENVIRONMENT = "Dual Core 64 bits"

### Site-wide Changes

All pages inherit from the `base.html` template. To change every page on the site 
simply edit (`<site>/templates/codespeed/base_site.html`) and override
the appropriate block:

* Custom title: you may replace the default "My Speed Center" for the title
  block with your prefered value:

        {% block title %}
            My Project's Speed Center
        {% endblock %}

* Replacing logo.svg: Place your logo in `<site>/static/images/logo.svg`
* Logo with custom filename: Place your logo in `<site>/static/images/` and add a block like
  this to `base_site.html`:

        {% block logo %}
            <img src="{{ MEDIA_URL }}images/my-logo.jpg" width="120" height="48" alt="My Project">
        {% endblock logo %}

  n.b. the layout will stay exactly the same for any image with a height of
  48px (any width will do)

* Custom JavaScript or CSS: add your files to the `<site>/static/js` directory
  and extend the `extra_head` template block:

        {% block extra_head %}
            {{ block.super }}
            <script type="text/javascript" src="{{ MEDIA_URL }}static/js/my_cool_tweaks.js">
        {% endblock extra_head %}

### Specific Pages

Since `<site>/templates` is the first entry in the template `DIRS` you
may override any template on the site simply by creating a new one with the
same name.

* About page: create `<site>/templates/about.html`:

        {% extends "codespeed/base_site.html" %}
        {% block title %}{{ block.super }}: About this project{% endblock %}
        {% block body %}
            <div id="sidebar"></div>
            <div id="about" class="about_content clearfix">
                Your content here
            </div>
        {% endblock %}

### Baselines and Comparison view executables

* The results associated to an executable and a revision which has a non blank
  tag field will be listed as a baseline option in the Timeline view.
* Additionally, the Comparison view will show the results of the latest revision
  of projects being tracked as an executable as well.

### Defaults

The file `codespeed/settings.py` lists every parameter with a comment and a
full example; override the ones you need in `<site>/settings.py`.

### General settings

* `WEBSITE_NAME`: The RSS results feed will use this parameter as the site name
* `DEF_BASELINE`: Defines which baseline option will be chosen as default in
  the Timeline and Changes views.
* `DEF_ENVIRONMENT`: Defines which environment should be selected as default
  in the Changes and Timeline views.
  Without it, the first *active* environment is used.
* `CHANGE_THRESHOLD`
* `TREND_THRESHOLD`

### Home Page

The main customization for the homepage is to display either the reports
(daily changes) or the historical graphs (improvement over time).

* `SHOW_REPORTS`: If set to `True` displays a table and RSS feed with the latest results
* `SHOW_HISTORICAL`: Displays two graphs comparing tagged and latest versions of the default executable and project to the configured baseline.

  To activate the historical graphs you will need to set the following settings (using values that work with the test data):

  * `DEF_BASELINE = {'executable': 'baseExe', 'revision': '444'}`
  * `DEF_EXECUTABLE = "myexe O3 64bits"`

### Changes View

* `DEF_EXECUTABLE`: in the Changes view, a random executable is chosen as
  default. It that doesn't suite you, you can specify here which one should be
  selected. You need to specify its id (since the name alone is not unique).

### Timeline View

* `DEF_BENCHMARK`: Defines the default timeline view. Possible values:
  * `None`: will show a grid of plot thumbnails, or a text message when the number of plots exceeds 30
  * `grid`: will always show as default the grid of plots
  * `show_none`: will show a text message (better default when there are lots of benchmarks)
  * `mybench`: will select benchmark named "mybench"

### Comparison View

* `CHART_TYPE`: Chooses the default chart type (normal bars, stacked bars or
  relative bars)
* `NORMALIZATION`: Defines whether normalization should be enabled as default
  in the Comparison view.
* `CHART_ORIENTATION`: horizontal or vertical
* `COMP_ENVIRONMENTS_DEFAULT`: `all` (the default) checks every active
  environment; `default` checks only `DEF_ENVIRONMENT`, or the first active
  environment.
* `COMP_EXECUTABLES`: per default all executables will be checked. When there
  are a large number of tags or executables, it is better to only select a few
  so that the plots are not too cluttered.
  Given as a list of tuples containing the name of an executable + commitid of a revision. An 'L' denotes the last revision. Example:

```python
COMP_EXECUTABLES = [
    ('myexe', '21df2423ra'),
    ('myexe', 'L'),
]
```
* `COMPARISON_COMMIT_TAGS: Defines a list of tags to display on the comparison page. This comes
  handy when there are a lot of tags. It defaults to ``None`` which means display all the available
  tags.

### VCS Provider Specific Settings

#### Github

* ``GITHUB_OAUTH_TOKEN`` - Github oAuth token to use for authenticating against
  the Github API. If not provided, it will default to unauthenticated API requests
  which have low rate limits so an exception may be thrown when retrieving info
  from the Github API due to the rate limit being reached.

## Getting help and reporting bugs

Questions, suggestions and bug reports for this fork belong on the
[GitHub issue tracker](https://github.com/python/codespeed/issues).
The original project's Google group and issue tracker are no longer active.

## History and license

Codespeed was written by Miquel Torres and contributors (see `AUTHORS`). It is
licensed under the GNU Lesser General Public License v2.1 (see `LICENSE`), this
fork keeps that license.
