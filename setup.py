from setuptools import setup, find_packages

setup(
    name="frappe_attendance",
    version="0.0.1",
    description="ZKBioTime attendance integration for ERPNext",
    packages=find_packages(),
    zip_safe=False,
    include_package_data=True,
)
