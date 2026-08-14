# csv2json-cli

Our log retention job exports an archive index as CSV: one header row, then one
row per archived file. csv2json-cli turns that export into a JSON array so the
index can be loaded by dashboards and scripts without a CSV parser.

## Usage

```
git clone https://github.com/ladimirlosev1/csv2json-cli
cd csv2json-cli
python -m src.csv2json archive-index.csv --out build/archive-index.json
```

Sample input:

```
path,bytes,archived_on
logs/app-2024-05-01.log.gz,20481,2024-05-02
logs/app-2024-05-02.log.gz,19004,2024-05-03
```

The result is a JSON array with one object per row, keys taken from the header.

## Behaviour

- Header names are trimmed; blanks become `column_N` and repeats become `name_2`
- Fully empty lines are skipped instead of producing empty objects
- A row whose field count differs from the header stops the run with exit code 2
- Output goes to stdout unless `--out` is given; parent folders are created
- `--delimiter` sets the separator, `--indent 0` prints compact JSON

## Caveats

- A file with only a header row produces `[]`, not an error
- `--typed` guesses numbers, booleans and nulls; leave it off for ID columns
- No nested output: every value stays a scalar

## Tests

```
python -m unittest discover -s tests -t .
```
