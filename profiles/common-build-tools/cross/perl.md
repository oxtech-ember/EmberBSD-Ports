# Cross-building Perl 5.44 for the common stack

[Perl 5.44.0](https://dev.perl.org/perl5/) remains the current stable release
as checked on 2026-10-12. Its [release announcement](https://www.nntp.perl.org/group/perl.perl5.porters/2026/07/msg271063.html)
publishes the matching source SHA256.

The complete `lang/perl5` recipe supplies Perl 5.44.0nb9, its shared library,
threaded interpreter, XS modules, development headers and manuals. Clang's
installed scan-build programs depend on this target package. The build uses
macOS for compilation and a stored, target-measured Configure result for each
platform. An ordinary package build needs no target device.


## Reproducible inputs

[Prepare inputs and capture target Configure answers](perl/inputs-and-capture.md).

## Stored Configure answers

[See the stored configuration contract](perl/inputs-and-capture.md#stored-configure-answers).

### Capturing a new platform or Perl version

[Capture a new platform configuration](perl/inputs-and-capture.md#capturing-a-new-platform-or-perl-version).

<a id="pkgsrc-recipe-perl-5440-pkg_optionsperl-64bitautothreads"></a>

## Building

[Build the target package and review portability changes](perl/build-and-portability.md).

## Portability fixes

[Review portability fixes](perl/build-and-portability.md#portability-fixes).

## Selected Darwin search paths

[Review Darwin search paths and install-name selection](perl/darwin.md).

## Selected Darwin install-name tool

[Select and validate the Darwin install-name tool](perl/darwin.md#selected-darwin-install-name-tool).

## Checks

[Run Perl source and installed checks](perl/validation.md).

## Current boundary

[Read the accepted result and remaining limits](perl/validation.md#current-boundary).

## Perl in other cross recipes

[Use Perl from other cross recipes](perl/other-recipes.md).
