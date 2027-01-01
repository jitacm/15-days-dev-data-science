"""Complaint analysis for ComplaintLens."""

from .response_analysis import timely


def products(d):
    return d.Product.value_counts(dropna=False)


def summary(d):
    return {
        "Complaints": len(d),
        "Companies": d.Company.nunique(),
        "Products": d.Product.nunique(),
        "Timely · %": timely(d)[0],
    }
