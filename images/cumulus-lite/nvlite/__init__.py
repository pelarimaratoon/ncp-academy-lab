"""nv-lite: a small, honest NVUE-style CLI that drives FRR + Linux inside a lab container.

It is NOT Cumulus Linux and NOT the real NVUE.  It understands the subset of
`nv set / nv unset / nv config ...` that the NCP training labs use and translates it
into Linux (iproute2) commands and an FRR configuration.  See docs/nv-lite.md.
"""

__version__ = "0.1.0"
