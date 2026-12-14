# Stock sentiment dashboard

A Streamlit prototype for viewing stock-price history alongside sentiment scores from Twitter, Reddit and news text. It contains technical-indicator calculations and provider integrations, **not a volatility forecasting model or validated trading strategy**.

## Methods

- [technical_analysis.py](technical_analysis.py) calculates moving averages, MACD, RSI, Bollinger bands, volume ratios and ATR from price data.
- [data_fetcher.py](data_fetcher.py) retrieves text through Tweepy, PRAW and NewsAPI; [app.py](app.py) obtains prices and company information through yfinance.
- [sentiment_analysis.py](sentiment_analysis.py) combines mean VADER compound scores (70%) and TextBlob polarity (30%). These weights are fixed heuristics, not learned or validated here.
- [database.py](database.py) defines SQLite-backed analysis, user and watchlist tables. The visible watchlist is held in Streamlit session state.

## Known issues

The app verifies the username and password against the local database before displaying the dashboard or watchlist. This is a local prototype login, not deployment-ready authentication. The JWT and decorator helpers are not used by the UI.

Provider failures and empty results both display `N/A` for that source and are excluded from the saved average. Empty price responses and short histories still need handling before indicators can be relied on. Scores are not investment advice or evidence of predictive performance.

## Local development

Use an isolated development instance, not a public deployment. After initializing the database, provision a local user with the existing `auth.create_user` helper before signing in.

```bash
git clone https://github.com/Zinga18018/stock-sentiment-dashboard.git
cd stock-sentiment-dashboard
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -c "from database import init_db; init_db()"
streamlit run app.py
```

On Windows, activate with `.venv\Scripts\activate`. `init_db` creates local tables; it is not called automatically by the app. Sentiment-module import may download the NLTK VADER lexicon.

The provider code reads these variables from `.env` or the environment:

```text
TWITTER_API_KEY
TWITTER_API_SECRET
TWITTER_ACCESS_TOKEN
TWITTER_ACCESS_TOKEN_SECRET
REDDIT_CLIENT_ID
REDDIT_CLIENT_SECRET
REDDIT_USER_AGENT
NEWS_API_KEY
```

Use only your own authorized credentials, never commit them, and check each provider's access requirements and data-use terms. Use a unique password for each provisioned user.

## License and contributions

The original README declares MIT licensing, but no `LICENSE` file is tracked in this checkout. No license terms have been added or changed here. Issues and pull requests are welcome; priorities are deployment hardening and tests using a rights-cleared frozen fixture.
