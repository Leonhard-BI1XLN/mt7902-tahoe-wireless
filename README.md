# MediaTek MT7902 Wi-Fi and Bluetooth for macOS Tahoe 26.7.3

An OpenCore compatibility kit for the MT7902 combo card on macOS 26.7.3 build **25G342**, including the **13D3:3596** USB Bluetooth variant. The tester reported working wireless on an ASUS B850M AYW GAMING WIFI with AMD Ryzen 5 9600X. On this machine macOS enumerated a native Wi-Fi port and a powered USB Bluetooth controller, with all five driver entries loaded.

| Component | Tested target |
| --- | --- |
| Wi-Fi | PCI 14C3:7902, AzureWave subsystem 1A3B:6040 |
| Bluetooth | USB 13D3:3596 |
| Bootloader | OpenCore 1.0.8, x86_64 |
| OS | macOS Tahoe 26.7.3, build 25G342, Darwin 25.6.0 |

AirDrop, Continuity, sleep/wake, WPA3-only networks, other USB IDs and other macOS builds still need separate testing.

## Download and prepare

Download the kit ZIP from [Releases](https://github.com/Leonhard-BI1XLN/mt7902-tahoe-wireless/releases). Unzip it and run **Prepare Kexts.command** on a Mac with Python 3 (Apple Command Line Tools provide it). Alternatively run `python3 prepare.py` in the extracted folder. You need internet access on the first run. The tool fetches two pinned upstream releases, checks their SHA-256 hashes, applies the Tahoe and Bluetooth adaptations, then verifies every output file. It creates a new **Kexts** folder beside the script. It runs without administrator privileges and makes no installation or boot changes.

## Install with OpenCore

1. Confirm your OS build with `sw_vers -buildVersion` and your device IDs before proceeding. Back up your working EFI and use a test USB you can select in the firmware boot menu.
2. Copy the four generated bundles into the test USB's `EFI/OC/Kexts`. Keep a single enabled copy of Lilu (1.7.2 tested). Check for duplicates of BlueToolFixup and competing drivers for this wireless card.
3. Merge the five **Kernel → Add** entries from `OpenCore-snippet.plist` into your existing configuration after Lilu, in the supplied order. The fifth entry loads the Wi-Fi menu plugin inside the fourth bundle. Also merge the snippet's two Bluetooth **NVRAM → Add/Delete** items, preserving other boot arguments and NVRAM entries. These Bluetooth values are shared across boots. Keep a record of their previous values.
4. Validate with the ocvalidate version matching your OpenCore. Boot the test USB and select Tahoe. Check for the Wi-Fi port under Network, connect to a WPA2-Personal network and test with Ethernet disconnected. Pair a Bluetooth device independently.
5. For fallback, select your original EFI in the firmware boot menu. To undo the test configuration, restore the saved EFI. If you need to restore the two Bluetooth NVRAM values as well, use the values recorded in step 3.

## 中文快速说明

适用的实测组合是 **MT7902（14C3:7902）+ 蓝牙 13D3:3596 + Tahoe 26.7.3（25G342）**。从 Releases 下载 ZIP，解压后运行 **Prepare Kexts.command**，生成的 Kexts 文件夹里有四个驱动。复制到测试 U 盘的 EFI/OC/Kexts，把示例 plist 的五条驱动记录和两项蓝牙 NVRAM 设置合并到自己的配置，保留已有的 Lilu。示例 plist 只是配置片段，整份覆盖会丢失你的启动配置。用同版本 ocvalidate 检查，保留原 EFI 以便随时回退。

## Changes and credits

- Wi-Fi uses [jigyanshu-codes' MT7902 port](https://github.com/jigyanshu-codes/WTLWireless/tree/90fdba995aaa1e3fca0e8c784e1a6ab075fb36c6) of [watchthelight-labs/WTLWireless](https://github.com/watchthelight-labs/WTLWireless). This adaptation uses the 25G342 networking ABI, narrows PCI matching to MT7902 and selects the native interface in the device personality. The public configuration clears two example open-network names present in the upstream defaults. The driver executables match those tested.
- Bluetooth uses [jigyanshu-codes' MT7902 firmware loader and patcher](https://github.com/jigyanshu-codes/SimpleMtkBtFw/tree/913293257f6b1207f6c6b9e01bb538c5749807a4), derived from SimpleMtkBtFw. This kit selects the 13D3:3596 USB personality. [BlueToolFixup](https://github.com/acidanthera/BrcmPatchRAM) and [Lilu](https://github.com/acidanthera/Lilu) are from Acidanthera. Firmware is by MediaTek. See the upstream notices in `licenses/`.
- Wi-Fi build inputs and instructions are in [source/](source/README.md). To report a different board, include the macOS build, PCI and USB IDs and which features you tested. Remove serial numbers, MAC addresses, network names and account information from diagnostics.
