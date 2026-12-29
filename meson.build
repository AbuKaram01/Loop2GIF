project(
  'loop2gif',
  version: '0.1.0',
  meson_version: '>= 0.62.0',
  license: 'MIT',
)

python = import('python').find_installation('python3')
pkgdatadir = get_option('prefix') / get_option('datadir') / meson.project_name()

subdir('po')
subdir('data')
subdir('src')

test(
  'unit tests',
  python,
  args: ['-m', 'unittest', 'discover', '-s', 'tests', '-t', '.'],
  workdir: meson.project_source_root(),
)
