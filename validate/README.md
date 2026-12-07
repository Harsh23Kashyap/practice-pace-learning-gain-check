# validate

validate_extension.py: a separate validator for results/extension/run-1/result.json. It does not import src/ or scripts/; it rebuilds the cohort and every statistic from the released data and PROTOCOL.md, plants 7 corruptions and checks each is rejected. Writes results/extension-validation.json (23 of 23 checks passed) and refuses to overwrite it.
