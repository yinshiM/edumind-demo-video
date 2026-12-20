#!/usr/bin/env bash
# Run in the build container with inputs in /src (read-only), output in /out.
set -euo pipefail
export LC_ALL=C SOURCE_DATE_EPOCH=1770000000
export P=/opt/media CROSS=x86_64-w64-mingw32
export PKG_CONFIG_LIBDIR=$P/lib/pkgconfig
export JOBS=${JOBS:-7}
cd /tmp
mkdir -p "$P"/{include,lib/pkgconfig}
for name in ffmpeg x264 libass harfbuzz fribidi freetype zlib; do
    mkdir "$name"
    tar xf /src/"$name".tar.* -C "$name" --strip-components=1
done
cat >win.ini <<'EOF'
[binaries]
c = 'x86_64-w64-mingw32-gcc'
cpp = 'x86_64-w64-mingw32-g++'
ar = 'x86_64-w64-mingw32-ar'
strip = 'x86_64-w64-mingw32-strip'
pkg-config = 'pkg-config'
windres = 'x86_64-w64-mingw32-windres'
[host_machine]
system = 'windows'
cpu_family = 'x86_64'
cpu = 'x86_64'
endian = 'little'
[built-in options]
c_args = ['-I/opt/media/include']
cpp_args = ['-I/opt/media/include']
c_link_args = ['-static','-L/opt/media/lib','-Wl,--no-insert-timestamp']
cpp_link_args = ['-static','-L/opt/media/lib','-Wl,--no-insert-timestamp']
EOF
meson_lib() {
    local name="$1"
    shift
    echo "Building $name"
    meson setup "$name-b" "$name" --cross-file win.ini --buildtype=release \
        --default-library=static --prefix="$P" --libdir=lib --wrap-mode=nodownload "$@"
    ninja -j"$JOBS" -C "$name-b" install
}
(
  cd zlib
  CC=$CROSS-gcc AR=$CROSS-ar RANLIB=$CROSS-ranlib CHOST=$CROSS ./configure --static --prefix="$P"
  make -j"$JOBS" libz.a
  cp libz.a "$P/lib/"
  cp zlib.h zconf.h "$P/include/"
  cp zlib.pc "$P/lib/pkgconfig/"
)
(
  cd x264
  ./configure --host=$CROSS --cross-prefix=$CROSS- --enable-static --disable-cli \
      --disable-opencl --bit-depth=8 --chroma-format=420 --prefix="$P"
  make -j"$JOBS" install-lib-static
)
meson_lib fribidi -Ddocs=false -Dbin=false -Dtests=false
meson_lib freetype -Dzlib=system -Dbzip2=disabled -Dpng=disabled -Dharfbuzz=disabled -Dbrotli=disabled -Dtests=disabled
meson_lib harfbuzz -Dtests=disabled -Dutilities=disabled -Ddocs=disabled -Dfreetype=disabled -Dglib=disabled
meson_lib libass -Dfontconfig=disabled -Ddirectwrite=enabled -Dtest=disabled -Dcompare=disabled
cd ffmpeg
./configure --target-os=mingw32 --arch=x86_64 --cross-prefix=$CROSS- \
    --pkg-config=pkg-config --pkg-config-flags=--static \
    --extra-cflags="-I$P/include" --extra-ldflags="-L$P/lib -static -Wl,--no-insert-timestamp" \
    --extra-libs="-lstdc++ -lwinpthread" --enable-gpl --enable-libx264 --enable-libass --enable-zlib \
    --disable-autodetect --disable-network --disable-debug --disable-doc --disable-ffplay \
    --disable-protocols --enable-protocol=file,pipe,fd --disable-indevs --enable-indev=gdigrab \
    --disable-outdevs --disable-encoders --enable-encoder=libx264,aac,pcm_s16le,mjpeg,png,rawvideo,wrapped_avframe,subrip,ass \
    --disable-muxers --enable-muxer=mp4,mov,wav,pcm_s16le,image2,image2pipe,null,rawvideo,srt,ass,framemd5 \
    --disable-demuxers --enable-demuxer=mov,matroska,avi,flv,mpegps,mpegts,wav,mp3,aac,ogg,flac,aiff,asf,concat,ffmetadata,pcm_s16le,image2,image2pipe,png_pipe,jpeg_pipe,bmp_pipe,webp_pipe,srt,ass \
    --disable-decoders --enable-decoder=h264,hevc,vp8,vp9,av1,mpeg4,mpeg1video,mpeg2video,mjpeg,prores,wmv3,wmv2,wmv1,vc1,png,webp,bmp,rawvideo,aac,aac_fixed,mp3,mp3float,opus,vorbis,alac,flac,ac3,eac3,wmav1,wmav2,pcm_s16le,pcm_s24le,pcm_s32le,pcm_s16be,pcm_u8,pcm_f32le,pcm_f64le,ass,subrip \
    || { tail -80 ffbuild/config.log; exit 1; }
make -j"$JOBS" ffmpeg.exe ffprobe.exe
for exe in ffmpeg.exe ffprobe.exe; do
    $CROSS-objdump -p "$exe" | grep 'DLL Name'
    cp "$exe" /out/
done
