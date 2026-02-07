import subprocess
import sys
import re

class AudioDriver:
    def get_driver_name(self):
        result = subprocess.run(
            ["cat", "/proc/asound/cards"],
            capture_output=True,
            text=True
        )

        match = re.search(r']:\s*([^\s]+)', result.stdout)
        driver_name = match.group(1) if match else None

        return driver_name
    
    def disable_sof_driver(self):
        subprocess.run(["sudo", "mkdir", "-p", "/etc/modprobe.d"], check=True)

        config_text = "options snd-intel-dspcfg dsp_driver=1\n"
        subprocess.run(
            ["sudo", "tee", "/etc/modprobe.d/alsa-no-sof.conf"],
            input=config_text.encode(),
            check=True,
        )

        subprocess.run(["sudo", "update-initramfs", "-u"], check=True)
    
    def enable_sof_driver(self):
        subprocess.run(["sudo", "rm", "-rf", "/etc/modprobe.d"], check=True)

if __name__ == "__main__":
    driver = AudioDriver()

    message = 'This script have the commands. Type --help to see the list.'
    help_message = """\
The list of script commands: 
    
--driver  - show the current audio driver in use.
--enable  - enable the SOF driver.
--disable - disable the SOF driver.

Recommended to run script as sudo root to make the changes in system.
"""

    try:
        arg = sys.argv[1]

        match arg:
            case '--help':
                print(help_message)
            case '--driver':
                print(driver.get_driver_name())
            case '--enable':
                driver.enable_sof_driver()

                print('The SOF driver is enabled. Reboot your system to apply the changes.')
            case '--disable':
                driver.disable_sof_driver()

                print('The SOF driver is disabled. Reboot your system to apply the changes.')
        
    except IndexError:
        print(message)