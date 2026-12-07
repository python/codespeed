from pathlib import Path

from setuptools import setup, find_packages

setup(
    name='codespeed',
    version='0.13.0',
    author='Miquel Torres',
    author_email='tobami@gmail.com',
    url='https://github.com/python/codespeed',
    download_url='https://github.com/python/codespeed/tags',
    license='GNU Lesser General Public License version 2.1',
    keywords=['benchmarking', 'visualization'],
    python_requires='>=3.10',
    install_requires=['django', 'isodate', 'matplotlib'],
    packages=find_packages(exclude=['speed_python', 'speed_pypy']),
    long_description=Path(__file__).with_name('README.md').read_text(
        encoding='utf-8'),
    long_description_content_type="text/markdown",
    description='A web application to monitor and analyze the performance of your code',
    include_package_data=True,
    zip_safe=False,
    classifiers=[
        'Environment :: Web Environment',
        'Framework :: Django',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: GNU Lesser General Public License v2 (LGPLv2)',
        'Operating System :: OS Independent',
        'Programming Language :: Python',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3 :: Only',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Programming Language :: Python :: 3.13',
        'Programming Language :: Python :: 3.14',
        'Topic :: Internet :: WWW/HTTP :: WSGI :: Application',
    ]
)
