# Revenue Forecasting Service

A microservice built with Flask and Docker that provides a machine learning model to forecast daily revenue based on historical data. The application includes a simple web dashboard for interacting with the service and visualizing model performance drift.

## Table of Contents
* [Features](#features)
* [Technologies Used](#technologies-used)
* [Prerequisites](#prerequisites)
* [Getting Started](#getting-started)
* [API Endpoints](#api-endpoints)
* [Project Structure](#project-structure)
* [License](#license)

## Features
* **Model Training:** Trains a supervised learning model on historical revenue data for various countries.
* **Revenue Prediction:** Predicts future daily revenue for a specified country and date.
* **Dockerized Application:** The entire service runs within a Docker container for easy deployment and dependency management.
* **Web Dashboard:** A simple front-end interface to trigger training, make predictions, and view a performance drift chart.
* **Performance Monitoring:** The application logs model predictions and monitors for performance drift over time.

## Technologies Used
* **Python:** The primary programming language.
* **Flask:** A lightweight web framework for building the API and serving the dashboard.
* **Docker:** For packaging the application and its environment.
* **Scikit-learn:** The machine learning library used for building the forecasting model.
* **Pandas:** For data manipulation and time-series feature engineering.
* **Plotly.js:** A JavaScript library for interactive data visualization on the dashboard.

## Prerequisites
You need to have **Docker** installed on your machine to build and run this project.

## Getting Started

### 1. Clone the repository
```bash
git clone <your_github_repo_url>
cd ibm-aie-capstone-revenue