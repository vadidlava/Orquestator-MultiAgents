"""Build Orquestator bundles from a source checkout."""

if __package__:
    from .bundles.builder import main
else:
    from bundles.builder import main


if __name__ == "__main__":
    main()
