"""Setup script for GNOME Translator."""

from setuptools import setup, find_packages

with open('README.md', 'r', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='gnome-translator',
    version='0.1.0',
    description='A beautiful translation tool for GNOME',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='Your Name',
    author_email='your.email@example.com',
    url='https://github.com/yourusername/gnome-translator',
    packages=find_packages(),
    package_dir={'': 'src'},
    install_requires=[
        'PyGObject>=3.42.0',
        'pynput>=1.7.6',
        'googletrans==4.0.0rc1',
    ],
    extras_require={
        'dev': [
            'pytest>=7.0.0',
            'black>=22.0.0',
            'flake8>=4.0.0',
        ],
    },
    entry_points={
        'console_scripts': [
            'gnome-translator=main:main',
        ],
    },
    classifiers=[
        'Development Status :: 3 - Alpha',
        'Intended Audience :: End Users/Desktop',
        'Topic :: Utilities',
        'License :: OSI Approved :: MIT License',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Operating System :: POSIX :: Linux',
        'Environment :: X11 Applications :: GTK',
    ],
    python_requires='>=3.10',
)
