#!/bin/bash
echo "Starting VFS Enhanced Bot System..."
echo

# Start API Server
echo "Starting API Server..."
cd dashboard && python3 api_server.py &
API_PID=$!
sleep 5

# Start Bot Monitor
echo "Starting Bot Monitor..."
cd ..
python3 vfs_appointment_bot/enhanced_main.py -sc AO -dc BR --continuous &
BOT_PID=$!

echo
echo "VFS Enhanced Bot System started!"
echo
echo "Dashboard: http://localhost:5000"
echo "Logs: Check logs/ directory"
echo
echo "Press Ctrl+C to stop all services..."

# Wait for interrupt
trap "kill $API_PID $BOT_PID; exit" INT
wait
