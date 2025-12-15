import pandas as pd
import numpy as np
import logging

# --- DataManager Class ---
class DataManager:
    def fetch_historical_data(self, symbol, days):
        """
        Generate simulated historical OHLCV data for the given symbol.
        :param symbol: str, the trading symbol (not used in this simulation).
        :param days: int, the number of past days to simulate data for.
        :return: pd.DataFrame with OHLCV data.
        """
        np.random.seed(42)
        dates = pd.date_range(end=pd.Timestamp.today(), periods=days)
        data = {
            'Date': dates,
            'Open': np.random.uniform(100, 200, len(dates)),
            'High': np.random.uniform(100, 200, len(dates)) + 10,
            'Low': np.random.uniform(90, 190, len(dates)) - 10,
            'Close': np.random.uniform(100, 200, len(dates)),
            'Volume': np.random.randint(1000, 5000, len(dates))
        }
        return pd.DataFrame(data).set_index('Date')

# --- TradingStrategy Class ---
class TradingStrategy:
    def generate_signals(self, dataframe):
        """
        Generate trading signals based on SMA crossover and RSI indicators.
        :param dataframe: pd.DataFrame, OHLCV data.
        :return: pd.DataFrame with signals.
        """
        dataframe['SMA_20'] = dataframe['Close'].rolling(window=20).mean()
        dataframe['SMA_50'] = dataframe['Close'].rolling(window=50).mean()
        delta = dataframe['Close'].diff()
        gain = np.where(delta > 0, delta, 0)
        loss = np.where(delta < 0, -delta, 0)
        avg_gain = pd.Series(gain).rolling(window=14).mean()
        avg_loss = pd.Series(loss).rolling(window=14).mean()
        rs = avg_gain / avg_loss
        dataframe['RSI'] = 100 - (100 / (1 + rs))
        signals = []
        for i in dataframe.index:
            if i >= 50:
                sma_20 = dataframe.loc[i, 'SMA_20']
                sma_50 = dataframe.loc[i, 'SMA_50']
                rsi = dataframe.loc[i, 'RSI']
                if sma_20 > sma_50 and rsi < 30:
                    signals.append('BUY')
                elif sma_20 < sma_50 and rsi > 70:
                    signals.append('SELL')
                else:
                    signals.append('HOLD')
            else:
                signals.append('HOLD')
        dataframe['Signal'] = signals
        return dataframe

# --- PortfolioManager Class ---
class PortfolioManager:
    def __init__(self):
        self.cash = 10000
        self.shares = 0
        self.log = []
        logging.basicConfig(filename='trading_log.txt', level=logging.INFO, 
                            format='%(asctime)s - %(message)s')
    def execute_order(self, signal, price):
        if signal == 'BUY' and self.cash >= price:
            self.shares += 1
            self.cash -= price
            self.log.append(f"BUY at price {price}")
        elif signal == 'SELL' and self.shares > 0:
            self.shares -= 1
            self.cash += price
            self.log.append(f"SELL at price {price}")
    def report_status(self):
        logging.info(f"Current cash: {self.cash}, Shares: {self.shares}")

# --- Back Tester ---
def main():
    data_manager = DataManager()
    strategy = TradingStrategy()
    portfolio = PortfolioManager()
    data = data_manager.fetch_historical_data('SYM', 100)
    signal_data = strategy.generate_signals(data)
    for i, row in signal_data.iterrows():
        portfolio.execute_order(row['Signal'], row['Close'])
        portfolio.report_status()
    print(f"Final portfolio value: {portfolio.cash + portfolio.shares * signal_data['Close'].iloc[-1]}")

if __name__ == "__main__":
    main()