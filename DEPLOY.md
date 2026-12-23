# Run and serve the replay

Download or clone the [product branch](https://github.com/tianzelabs/skit/tree/product). From its root, run the following commands. Python uses its standard-library SQLite module. The report includes all the data and code needed by the browser.

```sh
out=$(mktemp -d)
mkdir "$out/site"
python3 experiments/sql-perceptron/run.py "$out/perceptron.sqlite"
python3 experiments/sql-perceptron/report.py "$out/perceptron.sqlite" "$out/site/index.html"
```

Open `$out/site/index.html` directly for offline use. To serve it on the local machine, run:

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory "$out/site"
```

Visit [the local replay](http://127.0.0.1:8000/). For a static host, publish only the generated `index.html`. The SQLite file stays outside the web root and can be queried locally. The attention experiment runs separately as a [command-line verifier](experiments/sql-attention/README.md).
