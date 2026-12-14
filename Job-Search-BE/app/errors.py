"""Errors the services raise. The controllers turn them into HTTP responses."""


class ScrapeError(Exception):
    """The job boards could not be scraped."""


class JobNotFoundError(Exception):
    """No saved job has the requested URL."""
