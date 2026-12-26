# English edition

This working edition includes Retina Lab, Campaigns, Matrix, Scientist, Retina Origins, the offline dashboards and the research library. English is the default reading language. The first translation pass used local machine translation with targeted editorial and technical review. A complete, independent scientific language review is still pending. Check the source before quoting or publishing a result. Translation adds no experimental evidence.

## Reproduce and compare

Run from the project root on Linux. The single reference environment where Origins, Scientist, and all 8 suites pass cleanly is CPython 3.12.14 on Linux x86-64 glibc 2.41. The repository pin is [`.python-version`](.python-version). Install the unified dependencies for every suite, including `tests/phase5` and `tests/phase5_ext`. Run the numerical checks without Python optimization.

```sh
python3 -m pip install -r retina_matrix/requirements.txt -r scripts/phase5/requirements.txt -r retina_lab/requirements.txt
python3 -m retina_english verify
python3 -m retina_lab verify
python3 -m retina_matrix verify
python3 -m retina_origins verify
for suite in phase4 phase5 phase5_ext lab campaigns matrix origins english
do
    python3 -m unittest discover -s "tests/$suite" || exit 1
done
```

Do not combine `scripts/requirements.txt` (`h5py==3.16.0`) with `scripts/phase5/requirements.txt` (`h5py==3.15.1`).

For strict Matrix verification supply authorized OCT, image and ERG inputs separately. The distribution does not include those external files.

```sh
python3 -m retina_matrix verify --require-all --oct-zip "$OCT5K_ZIP" --originals "$RASTI_ROOT" --erg-file "$ERG_FILE"
```

The reference edition is commit `9dd0de982c3c0a3a8eed6483c2d0f44106085953`, including Origins. The offline archive contains only its tracked files. The mapping in [paths](migration/paths.json) relates old and current filenames. Existing data licenses, source titles, external identifiers, signed records, evidence levels and negative results retain their original meaning. A source receipt can name an archived path when its digest refers to the archived bytes. The English integrity manifests refer to the English files.

```sh
python3 -m retina_english restore ../original
python3 -m retina_english export manifests/matrix/rho.json
python3 -m retina_english export --schema legacy manifests/matrix/rho.json
```

See the [three lab protocols](reports/lab), [seven Matrix reports](reports/matrix) and [four Scientist reports](reports/scientist). These are reading copies. Use the original files for exact replay. Run `python3 scripts/english_reports.py` to check the Lab and Matrix copies.

Restore refuses to overwrite a directory. Use a separate working copy of the restored edition for historical data collection and full regeneration with the original cache directory names, CLI flags and pinned versions. Historical code and logs may use Portuguese. In that edition the Phase 2 link checker predates Origins, later Phase 5 references and the ERG guide. The English checker validates those references in their respective scopes. Use the phase verification scripts to check the English edition. Historical generator examples describe their original environment. Do not run a data refresh over a reviewed edition.

## Compatibility and terminology

The English CLI and browser views translate known project labels. HTTP clients may request English field names with `X-Retina-English: schema-1`. Legacy machine contracts, identifiers, study names, seed inputs, pre-registrations and hashes remain available for replay. The export command reads JSON. Its legacy mode copies the supplied file byte for byte. It cannot infer a historical record from a translated copy.

**RPE** means retinal pigment epithelium. **Rod** and **cone** refer to distinct photoreceptors. Cell-surface trafficking, abundance, dark activity, light response and recovery describe different measurements. An assay signal is neither a clinical outcome nor proof of visual recovery. F1 remains synthetic and F2 retrospective. No evidence grade changes through translation.

## Publication

The working GitHub address remains [danielnepo1/retinose-pigmentar](https://github.com/danielnepo1/retinose-pigmentar). Reserve the separate rename to `danielnepo1/retinitis-pigmentosa` for after review. Recheck availability before renaming. Update citation metadata, repository links, exported PDF links and contributors' remotes, then test both URLs, raw downloads, a clean clone and release links. Keep the previous name unused so redirects remain possible. No repository, access or license changes are required for local use.
