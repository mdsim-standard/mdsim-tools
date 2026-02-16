"""MDSim CLI entry point."""

import typer

from mdsim.validators import validate_device

app = typer.Typer(
    name="mdsim",
    help="CLI tools for the MDSim manufacturing device simulation standard.",
)


@app.command()
def validate(
    device_path: str = typer.Argument(help="Path to the device folder to validate"),
) -> None:
    """Validate an MDSim device package."""
    errors = validate_device(device_path)
    if errors:
        typer.secho("Validation FAILED:", fg=typer.colors.RED, bold=True)
        for error in errors:
            typer.secho(f"  - {error}", fg=typer.colors.RED)
        raise typer.Exit(code=1)
    else:
        typer.secho("Validation PASSED", fg=typer.colors.GREEN, bold=True)


if __name__ == "__main__":
    app()
