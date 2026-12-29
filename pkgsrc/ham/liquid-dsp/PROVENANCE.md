# liquid-dsp provenance

This recipe uses upstream liquid-dsp 1.8.4, tag `v1.8.4`, from the official
GitHub repository. `distinfo` records the original codeload archive hashes.
The upstream MIT license is installed with the package.

The local CMake patches keep FFTW as the common shared `math/fftw` dependency.
They propagate the imported FFTW include and link target to liquid's object
libraries, correct the imported target's include directory, and enable the
generated FFTW selection macro. The API and FFT implementation are unchanged.

The package builds the portable shared CPU library. SIMD discovery, examples,
tests, benchmarks, sandbox programs, docs, and build timestamps are disabled.
