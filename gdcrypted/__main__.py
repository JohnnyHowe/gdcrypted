import argparse
import logging
import subprocess
import time
from pathlib import Path

from .log import configure_logging
from .pipeline.pipeline_runner import PipelineRunner
from .pipeline.load_pipeline import load_pipeline


def main() -> None:
	parser = argparse.ArgumentParser(description="Run a pipeline by name.")
	parser.add_argument("filepath", type=Path, help="Path to the pipeline configuration")
	parser.add_argument("name", help="Name of the pipeline to run")
	parser.add_argument("project_path", type=Path, help="Directory containing project.godot")
	parser.add_argument(
		"--export_path",
		type=Path,
		help=(
			"Override the export file path. Relative overrides start at the current working directory. "
			"Relative pipeline defaults start at the Godot project root. "
			"Missing directories are created automatically."
		),
	)
	parser.add_argument(
		"--clear_export_directory",
		action="store_true",
		help="Clear the export directory only if all entries are allowed export files. Applies to --export_path too.",
	)
	verbosity = parser.add_mutually_exclusive_group()
	verbosity.add_argument("-q", "--quiet", action="store_true", help="Only show gdcrypted warnings and errors.")
	verbosity.add_argument("-v", "--verbose", action="store_true", help="Show build commands and diagnostic details.")
	parser.add_argument("--no_color", action="store_true", help="Disable gdcrypted terminal colors.")
	args = parser.parse_args()
	configure_logging(quiet=args.quiet, verbose=args.verbose, color=not args.no_color)
	logger = logging.getLogger("gdcrypted")

	try:
		pipeline = load_pipeline(args.filepath, args.name)
	except (OSError, ValueError) as error:
		parser.error(str(error))

	start = time.perf_counter()
	try:
		runner = PipelineRunner(pipeline, args.project_path, args.export_path, clear_export_directory=args.clear_export_directory)
		runner.run()
	except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
		logger.error("Pipeline failed after %.1fs: %s", time.perf_counter() - start, error)
		raise SystemExit(1) from None

	logger.info("Export completed in %.1fs", time.perf_counter() - start)


if __name__ == "__main__":
	main()
