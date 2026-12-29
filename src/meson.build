conf = configuration_data()
conf.set('PYTHON', python.full_path())
conf.set('VERSION', meson.project_version())
conf.set('pkgdatadir', pkgdatadir)
conf.set('localedir', get_option('prefix') / get_option('localedir'))

configure_file(
  input: 'loop2gif.in',
  output: 'loop2gif',
  configuration: conf,
  install: true,
  install_dir: get_option('bindir'),
  install_mode: 'r-xr-xr-x',
)

install_subdir(
  'loop2gif',
  install_dir: pkgdatadir,
  exclude_directories: ['__pycache__', 'core/__pycache__', 'services/__pycache__', 'ui/__pycache__'],
)
