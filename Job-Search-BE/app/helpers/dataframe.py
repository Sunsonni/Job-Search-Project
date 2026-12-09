from app.models.job import JOB_COLUMNS


def dataframe_to_jobs(df) -> list[dict]:
    """Turn a scraped jobs DataFrame into one dict per job, keyed by JOB_COLUMNS.

    Missing columns and NaN values become None so SQLite stores them as NULL,
    and the posting date is converted to a string.
    """
    for column in JOB_COLUMNS:
        if column not in df.columns:
            df[column] = None

    table = df[JOB_COLUMNS].astype(object)
    table = table.where(table.notna(), None)

    jobs = []
    for values in table.itertuples(index=False, name=None):
        job = dict(zip(JOB_COLUMNS, values))
        if job["date_posted"] is not None:
            job["date_posted"] = str(job["date_posted"])
        jobs.append(job)
    return jobs
