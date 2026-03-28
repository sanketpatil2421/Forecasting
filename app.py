from flask import Flask, render_template, jsonify, request
import pandas as pd
import numpy as np
import os
import tempfile
from prophet import Prophet
from sklearn.metrics import mean_squared_error, mean_absolute_percentage_error
import traceback

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/forecast')
def forecast():
    try:
        # Load Kaggle train.csv
        df = pd.read_csv('store-sales-time-series-forecasting/train.csv')
        print(f"Loaded {len(df)} rows")
        
        # Preprocess
        df['date'] = pd.to_datetime(df['date'])
        df = df[df['sales'] > 0]  # Remove zero sales
        
        # Daily aggregate
        daily_sales = df.groupby('date')['sales'].sum().reset_index()
        daily_sales.columns = ['ds', 'y']
        
        # Promotions
        promo_df = df.groupby('date')['onpromotion'].sum().reset_index()
        promo_df = promo_df.rename(columns={'date': 'ds'})
        daily_sales = daily_sales.merge(promo_df, on='ds', how='left')
        daily_sales.rename(columns={'onpromotion': 'promotions'}, inplace=True)
        daily_sales['promotions'] = daily_sales['promotions'].fillna(0)
        
        print("Daily sales shape:", daily_sales.shape)
        
        # Prophet model
        model = Prophet(
            interval_width=0.8,
            yearly_seasonality=True,
            weekly_seasonality=True,
            changepoint_prior_scale=0.05
        )
        model.add_regressor('promotions')
        
        # Train/test split (last 90 days test)
        train_size = len(daily_sales) - 90
        train = daily_sales.iloc[:train_size]
        test = daily_sales.iloc[train_size:]
        
        model.fit(train)
        
        # Forecast
        future = model.make_future_dataframe(periods=30)
        future['promotions'] = 0
        forecast = model.predict(future)
        
        # Metrics
        y_true = test['y'].values
        y_pred = forecast['yhat'].tail(90).values
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        mape = 100 * np.mean(np.abs((y_true - y_pred) / y_true))
        
        # Prepare data for frontend
        result = {
            'dates': forecast['ds'].tail(31).dt.strftime('%Y-%m-%d').tolist(),
            'forecast': forecast['yhat'].tail(31).tolist(),
            'lower': forecast['yhat_lower'].tail(31).tolist(),
            'upper': forecast['yhat_upper'].tail(31).tolist(),
            'rmse': float(rmse),
            'mape': float(mape),
            'actual': test['y'].tail(30).tolist() if len(test) >= 30 else []
        }
        
        print(f"RMSE: {rmse:.1f}, MAPE: {mape:.1f}%")
        return jsonify(result)
    except Exception as e:
        print(f"Forecast error: {str(e)}")
        print(traceback.format_exc())
        return jsonify({'error': str(e)}), 500

@app.route('/upload_forecast', methods=['POST'])
def upload_forecast():
    try:
        if 'csv_file' not in request.files:
            return jsonify({'error': 'No CSV file uploaded'}), 400
        
        file = request.files['csv_file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Save to temp file
        with tempfile.NamedTemporaryFile(delete=False, suffix='.csv') as temp_file:
            file.save(temp_file.name)
            csv_path = temp_file.name
        
        print(f"Loaded uploaded CSV: {csv_path}, rows: {file.content_length}")
        
        # Load and preprocess (same as forecast)
        df = pd.read_csv(csv_path)
        df['date'] = pd.to_datetime(df['date'])
        df = df[df['sales'] > 0]
        
        daily_sales = df.groupby('date')['sales'].sum().reset_index()
        daily_sales.columns = ['ds', 'y']
        
        promo_df = df.groupby('date')['onpromotion'].sum().reset_index()
        promo_df = promo_df.rename(columns={'date': 'ds'})
        daily_sales = daily_sales.merge(promo_df, on='ds', how='left')
        daily_sales.rename(columns={'onpromotion': 'promotions'}, inplace=True)
        daily_sales['promotions'] = daily_sales['promotions'].fillna(0)
        
        print("Daily sales shape:", daily_sales.shape)
        
        # Prophet model (same)
        model = Prophet(
            interval_width=0.8,
            yearly_seasonality=True,
            weekly_seasonality=True,
            changepoint_prior_scale=0.05
        )
        model.add_regressor('promotions')
        
        train_size = len(daily_sales) - 90
        train = daily_sales.iloc[:train_size]
        test = daily_sales.iloc[train_size:]
        
        model.fit(train)
        
        future = model.make_future_dataframe(periods=30)
        future['promotions'] = 0
        forecast = model.predict(future)
        
        y_true = test['y'].values
        y_pred = forecast['yhat'].tail(90).values
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        mape = 100 * np.mean(np.abs((y_true - y_pred) / y_true))
        
        result = {
            'dates': forecast['ds'].tail(31).dt.strftime('%Y-%m-%d').tolist(),
            'forecast': forecast['yhat'].tail(31).tolist(),
            'lower': forecast['yhat_lower'].tail(31).tolist(),
            'upper': forecast['yhat_upper'].tail(31).tolist(),
            'rmse': float(rmse),
            'mape': float(mape),
            'actual': test['y'].tail(30).tolist() if len(test) >= 30 else []
        }
        
        print(f"Uploaded CSV - RMSE: {rmse:.1f}, MAPE: {mape:.1f}%")
        
        # Cleanup
        os.unlink(csv_path)
        
        return jsonify(result)
    except Exception as e:
        print(f"Upload forecast error: {str(e)}")
        print(traceback.format_exc())
        if 'csv_path' in locals():
            try:
                os.unlink(csv_path)
            except:
                pass
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)

