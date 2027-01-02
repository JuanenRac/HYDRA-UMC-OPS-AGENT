# Support Information 🛠️ (HYDRA-UMC-OPS-AGENT)

Thank you for using HYDRA-UMC-OPS-AGENT! Here is how you can get help:

## 📺 Video Tutorials & Demos

The best way to see how this project's own maintenance-incident lifecycle
works is through our official YouTube channel:
[youtube.com/@electrohobby3d](https://youtube.com/@electrohobby3d)

## ✉️ Direct Technical Inquiries

For questions about running the edge role on your own CM5, the
control-plane role on a development host, or anything not covered by the
README:
Email: `electrohobby3d@gmail.com`

## 🐛 Bug Reports

If `hydra-umc-ops-agent edge collect` reports the wrong project version, an
inaccurate health-check result, or a real secret shape that
`log_redaction.py` fails to redact (see `SECURITY.md` for that last one
specifically - report it privately, not as a public Issue), please open a
**GitHub Issue** in this repository - include the exact command you ran
and its full, real output.
*Please search existing issues before opening a new one.*

## ❌ What is NOT support?

- Deliveries 1-5 of a 6-delivery plan exist (evidence, diagnosis,
  human-approved change, canary deploy, verification). Of delivery 6, MQTT
  notifications and the signed channel exist (off by default); voice does not. Please
  do not open an Issue asking for something a later delivery has not shipped;
  see the README's own Roadmap section for what is planned.
- This project coordinates other real HYDRA-UMC/URTC projects
  (HYDRA-UMC-OS, HYDRA-UMC-UPDATER, HYDRA-UMC-SDK, etc.) - a real bug
  inside one of THOSE projects' own code belongs on their own issue
  tracker, not this one's.
