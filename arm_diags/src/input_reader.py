"""Input access for legacy files and Development 01 grouped inputs.

The default remains the legacy layout. No scientific processing is performed.
"""

import glob
import os

import xarray as xr


def _layout(parameter):
    layout = getattr(parameter, 'input_layout', 'legacy')
    if layout not in ('legacy', 'consolidated'):
        raise ValueError(f'Unsupported input_layout: {layout!r}')
    return layout


def find_input_files(parameter, category, legacy_pattern, *, site=None):
    """Preserve legacy glob order or resolve one explicit consolidated file."""
    if category not in ('observation', 'testmodel'):
        raise ValueError(f'Unsupported input category: {category!r}')
    if _layout(parameter) == 'legacy':
        return glob.glob(legacy_pattern)

    site = parameter.sites[0] if site is None else site
    if category == 'observation':
        directory = parameter.obs_path
        product = 'armdiags'
    else:
        directory = parameter.test_data_path
        product = ''.join(e for e in parameter.test_data_set if e.isalnum()).lower()
    filename = os.path.join(directory, f'{site[:3]}{product}{site[3:5].upper()}.c1.nc')
    if not os.path.isfile(filename):
        raise FileNotFoundError(f'Consolidated {category} file not found: {filename}')
    return [filename]


def open_input_dataset(parameter, filename, group, **kwargs):
    """Open the original dataset or its exact corresponding NetCDF group."""
    if _layout(parameter) == 'consolidated':
        return xr.open_dataset(filename, group=group, **kwargs)
    return xr.open_dataset(filename, **kwargs)


def resolve_input_file(parameter, category, legacy_filename, *, site=None):
    """Resolve an explicit legacy filename without changing legacy semantics."""
    if _layout(parameter) == 'legacy':
        return legacy_filename
    return find_input_files(parameter, category, legacy_filename, site=site)[0]


def input_sampling_label(parameter, filename, model_name, group):
    """Preserve the audited native sampling label for Development 01 inputs."""
    if _layout(parameter) == 'legacy':
        return filename.split(model_name)[-1][:3]
    # The validated SGP three_hourly group is copied from the 3hr file.
    # No frequency inference or resampling is introduced in Development 01.
    if group == 'three_hourly':
        return '3hr'
    raise ValueError(f'No Development 01 sampling label for group {group!r}')
