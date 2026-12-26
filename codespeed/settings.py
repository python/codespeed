"""Default settings for Codespeed"""

# General default options

# This name will be used in the reports RSS feed
WEBSITE_NAME = 'MySpeedSite'

# Name of the environment which should be selected as default
DEF_ENVIRONMENT = None

# Which executable + revision should be default as a baseline
# Given as the name of the executable and commitid of the revision
# Example: DEF_BASELINE = {'executable': 'baseExe', 'revision': '444'}
DEF_BASELINE = None

# Default value for the depth of the trend
# Used by reports for the latest runs and changes view
TREND = 10

# Threshold that determines when a performance change over the last result is
# significant
CHANGE_THRESHOLD = 3.0

# Threshold that determines when a performance change
# over a number of revisions is significant
TREND_THRESHOLD = 5.0

# Home view options

# Show report tables
SHOW_REPORTS = True

# Show historical graphs
SHOW_HISTORICAL = False

# Changes view options

# Executable that should be chosen as default in the changes view
# Given as the name of the executable.
# Example: DEF_EXECUTABLE = "myexe O3 64bits"
DEF_EXECUTABLE = None

# Whether to show the authors email address in the changes log
SHOW_AUTHOR_EMAIL_ADDRESS = True

# Timeline view options

# Default selected benchmark. Possible values:
#   None: will show a grid of plot thumbnails, or a
#       text message when the number of plots exceeds 30
#   "grid": will always show as default the grid of plots
#   "show_none": will show a text message (better
#       default when there are lots of benchmarks)
#   "mybench": will select benchmark named "mybench"
DEF_BENCHMARK = None

# Default number of revisions to be plotted
# Possible values 10,50,200,1000
DEF_TIMELINE_LIMIT = 50

# Number of benchmarks beyond which the timeline view
# is disabled as default setting. Too many benchmarks make
# the view slow, and put load on the database, which may be
# undeseriable.
TIMELINE_GRID_LIMIT = 30

# Number of benchmarks to be send in one grid request
# May be adjusted to improve the performance of the timeline grid view.
# If a large number of benchmarks is in the system,
# and the database is not fast, it can take a long time
# to send all results.
TIMELINE_GRID_PAGING = 4

# Number of revisions plotted per benchmark in the
# timeline grid. None keeps the count selected in
# the "Show the last" dropdown.
TIMELINE_GRID_REVISIONS = None

# Comparison view options

# The options are 'normal bars', 'stacked bars' and 'relative bars'
CHART_TYPE = 'normal bars'

# True will enable normalization as the default selection
# in the Comparison view. The default normalization can be
# chosen in the defaultbaseline setting
NORMALIZATION = False

# 'vertical' or 'horizontal' can be chosen as
# default chart orientation
CHART_ORIENTATION = 'vertical'

# Environments checked by default on the comparison
# page: 'all', or 'default' for DEF_ENVIRONMENT only
# (falling back to the first environment)
COMP_ENVIRONMENTS_DEFAULT = 'all'

# Which executable + revision should be checked as default
# Given as a list of tuples containing the
# name of an executable + commitid of a revision
# An 'L' denotes the last revision
# Example:
# COMP_EXECUTABLES = [
#     ('myexe', '21df2423ra'),
#     ('myexe', 'L'),]
COMP_EXECUTABLES = None

# List of tag names which should be included in the executables list
# on the comparision page.
# This comes handy where project contains a lot of tags, but you only want
# to list subset of them on the comparison page.
# If this value is set to None (default value), all the available tags will
# be included.
COMPARISON_COMMIT_TAGS = None

# Maximum length of the executable name used in the
# Changes and Timeline view. If the name is longer, the name
# will be truncated and "..." will be added at the end.
TIMELINE_EXECUTABLE_NAME_MAX_LEN = 22

# Maximum length of the executable name used in the
# Comparison view. If the name is longer, the name
# will be truncated and "..." will be added at the end.
COMPARISON_EXECUTABLE_NAME_MAX_LEN = 20

# True to enable median bands on Timeline view
USE_MEDIAN_BANDS = True


# Whether anonymous users can post results
ALLOW_ANONYMOUS_POST = True

# Whether auth needs to be over a secure channel
REQUIRE_SECURE_AUTH = True

# Github oAuth token to use when using Github repo type. If not
# specified, it will utilize unauthenticated requests which have
# low rate limits.
GITHUB_OAUTH_TOKEN = None
