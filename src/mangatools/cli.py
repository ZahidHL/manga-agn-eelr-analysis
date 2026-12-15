"""Shared command-line arguments for the scripts."""


def add_common_args(parser):
    parser.add_argument("--config", required=True,
                        help="YAML config of the object, e.g. configs/manga-8615-3701.yaml")
    parser.add_argument("--data-dir", default=None,
                        help="Folder with the FITS files (default: 'data_dir' in config, or ./data)")
    parser.add_argument("--outdir", default="outputs", help="Folder for figures (default: outputs)")
    parser.add_argument("--show", action="store_true", help="Also display figures interactively")
    return parser
