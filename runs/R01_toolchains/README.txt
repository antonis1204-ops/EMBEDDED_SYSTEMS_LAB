R01_toolchains: outputs of step 1 on the student's PC (WSL2, Ubuntu 24.04.1, x86_64), 4/12/2026.
Sent by the student as lab4_logs.tar.gz (SHA-256 94571273faac1ee089fd9abead266699bbdc1703dd2f14538c0852d9f2bbade3).
00 host and apt-get update, 01 crosstool-ng clone (commit f1a846af), 02 bootstrap, 03 configure (every run),
04 make, 05 make install, 06 list-samples, 07 Linaro (download, file, --version, 32-bit libraries, ldd).
The tar -xvf of Linaro and the grep of the samples were not saved (screen only).
08 (second archive, SHA-256 9ec91095...4a44): ./ct-ng arm-cortexa9_neon-linux-gnueabihf (step 8) and the .config it wrote.
