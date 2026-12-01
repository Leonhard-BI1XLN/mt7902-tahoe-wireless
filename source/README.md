# Rebuild Wi-Fi on macOS

Use Apple's x86_64 Command Line Tools and the macOS 15.5 SDK (the tested SDK header is the CLT 15.5 header). The ABI data here was generated against the running 25G342 kernel collection. From the compatibility-kit root:

```sh
KIT="$(pwd)"
git clone https://github.com/jigyanshu-codes/WTLWireless.git wifi-build
cd wifi-build
git checkout --detach 90fdba995aaa1e3fca0e8c784e1a6ab075fb36c6
git apply "$KIT/source/wifi.patch"
cp -R "$KIT/source/25G342" abi/
mkdir -p tahoe-sdk/IOKit/network
cp "$(xcrun --show-sdk-path)/System/Library/Frameworks/Kernel.framework/Headers/IOKit/network/IONetworkController.h" tahoe-sdk/IOKit/network/
(cd tahoe-sdk && patch -p1 < "$KIT/source/sdk-header.patch")
ABI=25G342 bash build.sh
```

Use the Wi-Fi core and native plugin in out/parts. Bluetooth uses the separate firmware loader. The SDK patch applies to a local working copy and gives four reserved networking slots their [Apple-declared signatures](https://github.com/apple-oss-distributions/IONetworkingFamily/blob/main/IONetworkController.h). With the tested system, the core and native plugin resolved their external symbols, and checks against the concrete Apple classes found 23 and 225 overrides on the expected slots. Compiler versions can affect executable hashes. The download tool reconstructs the tested executables directly from the pinned release.

To regenerate the ABI inputs on build 25G342, run the following in the patched Wi-Fi source directory:

```sh
LLVM_OBJDUMP="$(xcrun -f llvm-objdump)" python3 -I tools/kcabi/dump.py --out abi-dump --cache abi-cache
python3 -I tools/kcabi/genhdr.py gen abi-dump abi/25G342 --iface-class WTLWirelessNativeIf --impl src/native/WTLWirelessNativeIf.cpp src/native/WTLWirelessNativeReq.cpp
python3 -I tools/kcabi/genhdr.py check abi-dump abi/25G342
```

The Bluetooth device-matching adjustment is implemented in prepare.py. The upstream Bluetooth executables are used unchanged.
