import logging

from news.scheduler import run


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    run()


if __name__ == "__main__":
    main()
