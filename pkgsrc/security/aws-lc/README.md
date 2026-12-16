# AWS-LC for Rust applications

Use `../../security/aws-lc/buildlink3.mk` for a target that uses
`aws-lc-sys` with system library support. This recipe installs the
[upstream distribution layout](https://github.com/aws/aws-lc/tree/v5.18.0).
It keeps the OpenSSL headers and library names separate.

Build the Rust bindings with the host bindgen and the target headers.
The application must use the headers, bindings and shared libraries
from the same package. The explicit system directory makes the build
fail if the target installation is incomplete.

Check the executable with the SDK's `llvm-readelf -d`. Expect
`libcrypto-awslc.so.1` for a direct consumer. Check the runtime library
search path on a clean target. Exercise a signature or TLS operation
through the installed application.
