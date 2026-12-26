set -eu
mkdir -p out/k
curl -fsSL --retry 2 https://github.com/KhronosGroup/KTX-Software/releases/download/v4.4.2/KTX-Software-4.4.2-Linux-x86_64.tar.bz2 -o out/ktx.tbz
echo 'a8781bad05f9624edbf910b7f258cd0a4ba7d3e63b49ecc0a0ab440bf6a0a245  out/ktx.tbz'|sha256sum -c -
tar -xf out/ktx.tbz --strip-components=1 -C out/k
out/k/bin/toktx --version
