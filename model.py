import torch
import torch.nn as nn

class HospitalDemandForecaster(nn.Module):
    def __init__(self, input_size, hidden_size, num_layers, num_departments, forecast_horizon=3, dropout=0.2):
        """
        input_size: Total features (e.g., 10 departments + 2 seasonality flags + 1 schedule flag = 13)
        num_departments: The number of specific departments we want to predict bed counts for.
        forecast_horizon: 3 days (24, 48, 72 hours)
        dropout: Dropout probability for regularization
        """
        super(HospitalDemandForecaster, self).__init__()
        
        self.hidden_size = hidden_size
        self.forecast_horizon = forecast_horizon
        self.num_departments = num_departments
        
        # The LSTM processes the historical timeline
        self.lstm = nn.LSTM(
            input_size, 
            hidden_size, 
            num_layers, 
            batch_first=True, 
            dropout=dropout
        )
        
        # The fully connected layer maps the LSTM's "understanding" to the exact predictions.
        # We need an output for EVERY department for EVERY day in the forecast horizon.
        self.fc = nn.Linear(hidden_size, forecast_horizon * num_departments)

    def forward(self, x):
        # x shape: [batch_size, sequence_length (14 days), input_size]
        
        # 1. Pass the sequence through the LSTM
        lstm_out, (hidden_state, cell_state) = self.lstm(x)
        
        # 2. We only care about the LSTM's output at the very last time step 
        # to make our future predictions.
        last_time_step_out = lstm_out[:, -1, :] 
        
        # 3. Generate the raw flat predictions
        raw_predictions = self.fc(last_time_step_out)
        
        # 4. Reshape the output to explicitly represent [24h, 48h, 72h] per department
        # Output shape: [batch_size, 3 (days), num_departments]
        formatted_predictions = raw_predictions.view(-1, self.forecast_horizon, self.num_departments)
        
        return formatted_predictions


