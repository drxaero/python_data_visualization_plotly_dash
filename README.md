# Docker Deployment of a `Dash` App

## Introduction

This is my final project of Udemy course [Python Data Visualization: Dashboards with Plotly & Dash](https://www.udemy.com/course-dashboard-redirect/?course_id=5157698).
This repository demonstrates the docker deployment of a [Dash](https://dash.plotly.com/) dashboard.

## To deploy this app

To build the docker image, run:
```bash
mise docker-build
```

To run the docker container:
```bash
mise docker-run
```

# To check the health of the deployed app
```bash
mise docker-health
```
