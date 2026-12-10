"""The platform layer: picks the right platform module and offers its functions.

The rest of the app writes `from navdeck import platform_support as platform` and calls, for
example, `platform.detect_ides()`, without knowing which system it runs on.
On Windows the functions come from windows.py; on any other system from unsupported.py.
"""

import sys

if sys.platform == "win32":
    from navdeck.platform_support import windows as _chosen
else:
    from navdeck.platform_support import unsupported as _chosen

# Offer the chosen module's functions under the contract names (see base.py).
detect_ides = _chosen.detect_ides
get_appearance = _chosen.get_appearance
apply_window_material = _chosen.apply_window_material
start_hotkey = _chosen.start_hotkey
stop_hotkey = _chosen.stop_hotkey
set_start_with_windows = _chosen.set_start_with_windows
open_in_file_manager = _chosen.open_in_file_manager
