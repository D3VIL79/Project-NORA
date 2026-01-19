from ctypes import cast, POINTER
from comtypes import CLSCTX_ALL
from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

def change_volume(change_percent):
    # Get volume interface
    devices = AudioUtilities.GetSpeakers()
    interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
    volume = cast(interface, POINTER(IAudioEndpointVolume))

    # Get current volume (0.0 to 1.0)
    current = volume.GetMasterVolumeLevelScalar()

    # Convert percent to scalar
    delta = change_percent / 100
    new_volume = current + delta

    # Clamp between 0.0 and 1.0
    new_volume = max(0.0, min(1.0, new_volume))

    volume.SetMasterVolumeLevelScalar(new_volume, None)
