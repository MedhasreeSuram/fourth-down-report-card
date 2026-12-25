# Fourth Down Report Card

Grades college football fourth-down decisions (go for it, punt, or kick) against a simple
win-probability model, one game at a time. Starting with Georgia Tech.

> **Status:** work in progress. Nothing runs yet.

## Plan
- Pull FBS play-by-play from CollegeFootballData.com each week of the season
- Train a basic win-probability model and a fourth-down conversion model (logistic regression
  first), tested on held-out seasons with calibration checks
- Serve decisions through a small serverless AWS API and publish static game reports
- Define infrastructure with Terraform and deploy with GitHub Actions

## Data
Play-by-play comes from [CollegeFootballData.com](https://collegefootballdata.com). Raw API
responses are not stored in this repo or redistributed; only derived results are published.

## License
MIT