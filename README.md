# NWB Enhancement Proposal (NWBEP) Review

This repository is used to propose and manage the review of NWBEPs. NWBEPs provide a formal process for proposing and assessing enhancements to the NWB data standard.

## Create a NWBEP

Copy the [NWBEP template](templates/proposal.md) to `NWBEPXXX/proposal.md`, using the next free number from the table below, and follow the instructions in it.
If you drafted your proposal in Google Docs, convert it to markdown, figures included, with `python3 tools/nwbep.py gdoc-to-md <google-doc-url> NWBEPXXX`.

## Submit a NWBEP

Open a pull request with your proposal, then fill out [**this GitHub Issues form**](https://github.com/nwb-extensions/nwbep-review/issues/new?template=submit_a_nwbep.yaml) to submit the NWBEP to the NWB Technical Advisory Board for review.

## The Review Process

Read [REVIEW_PROCESS.md](REVIEW_PROCESS.md) for how proposals are reviewed on GitHub, for authors, reviewers and TAB shepherds.

Read the [NWB Proposal Review Process Policy](https://docs.google.com/document/d/1GbqDdsDsfJMkVGyzQUZwQKX6EOiA2IBEkgd2LtMK_Ik/edit#heading=h.a91wmumjusp8) to learn about how enhancements to the NWB core standard are proposed, evaluated, reviewed, and accepted.

Read the [NWBEP: Evaluation Working Group Policy](https://docs.google.com/document/d/1XflTt24Sutf4EbIxGk2h0o5i5U3WBDXR5nr_Mju-LkM/edit?tab=t.0#heading=h.q0asoiy807bz) to learn about how NWBEPs are evaluated.

**Questions?** Ask questions about the NWBEP process in the [NWB Help Desk](https://github.com/NeurodataWithoutBorders/helpdesk/discussions).

## Current NEPs

|  NWBEP | Title                                                     | Lead                                                                                                                            | URLs                                                                                                            | Review       | Status    |
|--------|-----------------------------------------------------------|---------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------|-------------|-----------|
|NWBEP001| Events | Ryan Ly | [google doc](https://docs.google.com/document/d/1qcsjyFVX9oI_746RdMoDdmQPu940s0YtDjb1en1Xtdw/edit?usp=sharing)  | [review](https://github.com/nwb-extensions/nwbep-review/issues/4#issuecomment-2536873655) | Released as part of [nwb-schema 2.10.0 (June 18, 2026)](https://github.com/NeurodataWithoutBorders/nwb-schema/releases/tag/2.10.0) and [pynwb 4.0](https://github.com/NeurodataWithoutBorders/pynwb/releases/tag/4.0.0)|
|NWBEP002| Probe devices and channel mapping in extracellular ephys  | Alessio Buccino |  [google doc](https://docs.google.com/document/d/1q-haFEEHEgZpRoCzzQsuSWCKN4QfMsTzLnlptLaf-yw/edit?usp=sharing) | | |
|NWBEP003| Multichannel volumetric imaging  | Daniel Sprague |  [google doc](https://docs.google.com/document/d/1IhhKwpPoXzPZTNXH7zCU_At4Py17aNJ6lYP_XaGX0wo/edit?usp=sharing) | | |
|NWBEP004| Optical Devices and Microscopy  | Alessandra Trapani |  [google doc](https://docs.google.com/document/d/1-dVEBuacvoM3hZk8GeinmQpNF4yh3Uvxz7WOWUpdvFY/edit?usp=sharing) | [reviews](https://github.com/nwb-extensions/nwbep-review/issues/4) | TAB review completed, PR against core was invited |


