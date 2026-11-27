# Native APT capability presets

Each preset is an ordinary small Debian metapackage. Its editable source
manifest lists capabilities and concrete package dependencies; the package
contains only its manifest and license/documentation. There is no replacement
package solver, privileged preset daemon, account mutation or data cleanup.

| Preset package | Capabilities |
| --- | --- |
| karyo-preset-everyday | Base Karyo desktop, browser, password manager and Python |
| karyo-preset-development | Native compiler/build/debug tools, Python environments and kubectl |
| karyo-preset-science-data | NumPy/SciPy, pandas, plotting and Jupyter notebooks |
| karyo-preset-ml-ai | Scientific Python plus scikit-learn and the Debian CPU PyTorch runtime |
| karyo-preset-bioinformatics | Scientific Python, SAM/VCF/BED and sequence/alignment/quality tools |

Scientific, ML and biological presets list their shared dependencies directly.
Removing one preset therefore does not require removing another metapackage.
APT retains packages still required by another installed preset. The CPU ML
selection makes no claim about proprietary GPU drivers or acceleration.

Inspect the actual native transaction before applying it:

```sh
sudo apt-get update
apt-get --simulate install karyo-preset-development
sudo apt-get install karyo-preset-development
apt-get --simulate remove karyo-preset-development
sudo apt-get remove karyo-preset-development
```

The removal command removes the selected metapackage, leaving applications,
shared dependencies and user files installed. No preset operation invokes
autoremove, purges application configuration or deletes datasets. An
administrator may review a separate native autoremove plan explicitly; that is
not part of removing a preset. Existing user data belongs to applications/users.

Everyday is selected in both base image recipes. Other presets are optional
post-install additions and can require network access to the normal signed
Debian/Karyo sources. They do not force the large scientific runtimes into each
ISO. kubectl is the inspected original upstream package in the signed Karyo
cohort; Workstation also installs it directly. Forge remains a separately
maintained optional input and is not silently replaced by another IDE.

Package composition alone is not acceptance. Empty-status native APT dependency
planning, shared-preset removal and the installed upgrade path must be observed
before a release claim. Package and data lifetimes remain native Debian behavior.


[Native package-consumer acceptance](VALIDATION_PRESET_LIFECYCLE.json) now covers
actual signed APT installation of development, science-data, ml-ai and
bioinformatics in one disposable Debian container. Removing science-data leaves
the other three presets, shared libraries and a temporary dataset marker intact.
NumPy/scikit-learn/PyTorch import and a CPU tensor operation pass afterward;
kubectl and samtools execute normally. The final dpkg audit is clean, exit is
zero and no OOM was recorded under the 768 MiB/one-CPU cap. This does not replace
the new image's everyday, graphical or installed upgrade gates.
