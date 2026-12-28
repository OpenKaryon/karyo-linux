# Hardware checks from a Live USB

`karyo-qa` is an optional diagnostic for checking Karyo Linux on a physical
computer. It is supplied separately through an opt-in configuration overlay.
Ordinary images do not contain it. It needs neither root nor a network connection.

A report describes one computer, one image and one session. It is not a
certification, and a device being listed does not show that it works. Record
what you actually observed, including anything you skipped.

## Before you start

- Back up important data. Verify the ISO and write it to a USB drive as described
  in [Installing a development image](INSTALLATION.md). Writing it erases that drive.
- Have a **second** USB drive ready for the report. Do not save to the Live USB.
- Boot the Live USB and stay in the live session. Avoid the installer. Its **Erase disk** option deletes the selected disk.
- Note the image version, edition and firmware mode (UEFI or BIOS).

The live session keeps new files in memory. **They are lost at shutdown,
restart or power loss**, so export the report before testing suspend.

## Create a report

Open Terminal as the normal live user, without `sudo`. If the shell reports that
`karyo-qa` is not found, this image does not include the diagnostic.

Preview the sanitized JSON on screen. This leaves no report file.

```sh
karyo-qa hardware
```

Save a report, using a file name that does not exist yet:

```sh
umask 077
karyo-qa hardware --output "$HOME/hardware-report.json"
```

To include the manual hardware checks, add `--interactive` and follow the
prompts. Answer y for success, n for a problem, a for absent hardware or
press Enter to skip a check.

```sh
karyo-qa hardware --interactive --output "$HOME/hardware-report-manual.json"
```

If a command fails, keep its message and exit status with your notes. Do not
retry it with `sudo`.

## Physical checklist

Mark each item **works**, **problem**, **not present** or **not tested**.
For a problem, note the steps, what happened and whether it happens again.

| Area | What to try |
| --- | --- |
| Boot | Cold boot to the desktop. Note long blank screens or errors |
| Display | Native resolution, scaling, brightness, flicker, tearing |
| External display | Connect, use and disconnect each video port |
| Graphics | Move windows and play a video. Look for corruption or freezes |
| Keyboard | All keys, layout switching, volume and brightness keys |
| Pointer | Touchpad clicks, scrolling, gestures, mouse, touchscreen or pen |
| Sound | Speakers, headphones and switching between them. Start at low volume |
| Microphone | Make a short test recording, listen to it, then delete it |
| Camera | Check the preview and any privacy shutter. No photo is needed |
| Wi-Fi | Find a network, connect, disconnect and reconnect |
| Ethernet | Plug in, load a page, unplug and plug in again |
| Bluetooth | Pair a device, use it, then remove the pairing |
| USB and card reader | Try each port with a non-critical device or card |
| Battery | Compare the charge indicator with the charger connected and removed |
| Heat and fans | Note unusual heat, noise or slowdowns during normal use |
| Suspend | **Export first.** Suspend, resume, then recheck display, sound and Wi-Fi |
| Power off | **Export first.** Shut down from the menu and confirm that power goes off |

The network checks are optional and are the only ones that need a connection.
Stop if the computer becomes too hot, smells unusual or behaves unsafely.
Do not open the case or change firmware settings for this checklist.

## Review privacy

Sanitizing reduces identifying details. **It cannot guarantee anonymity**. An
unusual combination of components may still identify a computer or its owner.
Read the whole file before sharing it:

```sh
less "$HOME/hardware-report.json"
```

Look for names, user or host names, email addresses, serial numbers, asset tags,
MAC or IP addresses, Wi-Fi and Bluetooth names, disk or partition IDs, file paths
and locations. Check your notes, file names, screenshots and photos too. Photos
may also contain location metadata.

If you find something private, do not share the file. Report the kind of data
exposed, not its value. If you edit a copy, say that it was edited. Share only
with the intended recipient, and prefer a private channel to a public issue.

## Export before shutdown

1. Connect the second USB drive and open it in the file manager.
2. Set `destination` to the folder shown there, then copy and compare:

   ```sh
   destination='/path/to/second-usb'
   cp -n "$HOME/hardware-report.json" "$destination/" &&
     cmp "$HOME/hardware-report.json" "$destination/hardware-report.json" &&
     sync && echo 'Copy matches'
   ```

3. Continue only if you see `Copy matches`. Repeat for the interactive report
   and your notes, changing the file name.
4. Eject the drive in the file manager and wait for it to finish.
5. Reconnect the drive and open the copied files. Eject it again before you
   unplug it.

Now test suspend and power off, and add those results to your notes on another
device or on paper. Remove the Live USB only once the computer is off.

## For image operators

The overlay must place the diagnostic at `usr/bin/karyo-qa` in the final root
filesystem, normally with mode `0755`. The overlay is built and supplied
separately. Nothing in this repository adds it to an image.

After extracting the root filesystem of the finished image into a new, empty
directory, run this from the repository root as an ordinary user:

```sh
sh tools/check-hardware-media.sh '/path/to/extracted rootfs'
```

Review these conditions before running the check.

- real `usr` and `usr/bin` directories, with no symbolic link in the path below
  the supplied root;
- a regular `karyo-qa` file that all users can execute, that group and others
  cannot write to, and that has no set-user-ID or set-group-ID mode;
- an ELF64 x86_64 executable header with a Linux-compatible ABI value.

Status `0` means accepted, `1` refused and `2` unusable arguments. The check
does not run the diagnostic, mount anything or change the directory. Do not
modify the directory while it runs.

Acceptance covers only these file properties. It does not verify who built the
file, that it starts, its library dependencies, its report contents or any
hardware. An ELF header alone also cannot prove that a file was built for Linux.
Verify the overlay's origin and checksum separately, and report this file check
separately from virtual machine and physical-device results.

The `distro-hardware-media` CTest entry exercises the check with synthetic files
only. It does not inspect an image.
