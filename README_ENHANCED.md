# VFS Enhanced Bot - Angola → Brazil/Portugal

A comprehensive automated system for securing visa appointment slots on vfsglobal.com, specifically designed for Angola residents applying to Brazil and Portugal.

## 🎯 Features

### ✅ Core Functionality
- **Multi-Country Support**: Angola → Brazil, Angola → Portugal
- **Real-time Monitoring**: Continuous appointment availability checking
- **Auto-Booking**: Instant appointment booking when slots become available
- **Multi-Profile Management**: Handle multiple applicants simultaneously
- **Advanced Captcha Handling**: Manual and automated captcha solving
- **Proxy & IP Rotation**: Avoid detection and rate limiting
- **Comprehensive Logging**: Detailed activity logs and reporting
- **Web Dashboard**: Modern React-based admin interface

### 🔧 Advanced Features
- **Smart Retry Logic**: Automatic retry on failures
- **Human-like Behavior**: Realistic browsing patterns
- **Session Management**: Persistent sessions with cookie handling
- **Rate Limit Handling**: Intelligent backoff strategies
- **Notification System**: Email, Telegram, and SMS alerts
- **Excel Import/Export**: Bulk profile management
- **Performance Analytics**: Success rates and performance metrics

## 🚀 Quick Start

### 1. Setup
```bash
# Clone and setup
git clone <repository-url>
cd vfs-appointment-bot

# Run comprehensive setup
python setup_enhanced.py

# Or manual setup
pip install -r requirements.txt
playwright install
```

### 2. Configuration
Edit `config/config.ini` with your details:

```ini
[vfs-credential]
email = your-vfs-email@example.com
password = your-vfs-password

[angola_brazil]
source_country = AO
destination_country = BR
visa_categories = Tourist,Business,Student
appointment_centers = Luanda,Huambo
refresh_interval = 3
auto_booking = true
```

### 3. Add Applicant Profiles
Edit `profiles.json` with applicant information:

```json
{
  "profile_001": {
    "profile_id": "profile_001",
    "full_name": "João Silva Santos",
    "passport_number": "AO123456789",
    "date_of_birth": "1990-05-15",
    "passport_expiry": "2028-03-20",
    "nationality": "Angolan",
    "email": "joao.santos@email.com",
    "phone": "+244923456789",
    "priority": "high"
  }
}
```

### 4. Start Monitoring

#### Command Line
```bash
# Angola → Brazil
python vfs_appointment_bot/enhanced_main.py -sc AO -dc BR --continuous

# Angola → Portugal  
python vfs_appointment_bot/enhanced_main.py -sc AO -dc PT --continuous

# With specific profiles
python vfs_appointment_bot/enhanced_main.py -sc AO -dc BR --profile-id profile_001
```

#### With Dashboard
```bash
# Start API server
python dashboard/api_server.py

# Start dashboard (in another terminal)
cd dashboard && npm start

# Access dashboard at http://localhost:3000
```

## 📊 Dashboard Features

### Real-time Monitoring
- Live appointment status
- Success rate tracking
- Session statistics
- Performance metrics

### Profile Management
- Add/edit/delete profiles
- Bulk import/export
- Priority settings
- Validation checks

### Logs & Analytics
- Real-time logs viewer
- Export logs (CSV/JSON)
- Performance analytics
- Error tracking

### Settings Panel
- Configuration management
- Proxy settings
- Notification preferences
- Captcha handling options

## 🔧 Configuration Options

### Appointment Settings
```ini
[angola_brazil]
source_country = AO
destination_country = BR
visa_categories = Tourist,Business,Student
appointment_centers = Luanda,Huambo
refresh_interval = 3  # seconds
auto_booking = true
priority_profiles = high
```

### Proxy Configuration
```ini
[proxy]
enabled = true
rotation_interval = 300  # seconds
max_failures = 3
country_specific = true
angola_proxies = proxy1.ao:8080,proxy2.ao:8080
brazil_proxies = proxy1.br:8080,proxy2.br:8080
portugal_proxies = proxy1.pt:8080,proxy2.pt:8080
```

### Captcha Handling
```ini
[captcha]
api_key = your-captcha-api-key  # Optional
service = 2captcha  # 2captcha, anticaptcha, deathbycaptcha
max_retries = 3
fallback_to_manual = true
```

### Notification Settings
```ini
[notification]
channels = email,telegram
rate_limit_notifications = 5
notification_cooldown = 300  # seconds
```

## 🌍 Supported Routes

### Angola → Brazil (AO → BR)
- **Visa Types**: Tourist, Business, Student, Work
- **Appointment Centers**: Luanda, Huambo
- **Processing Time**: Usually 15-30 days
- **Requirements**: Standard Brazilian visa requirements

### Angola → Portugal (AO → PT)
- **Visa Types**: Tourist, Business, Student, Work
- **Appointment Centers**: Lisbon, Porto (via VFS)
- **Processing Time**: Usually 10-20 days
- **Requirements**: Schengen visa requirements

## 🔒 Security Features

### Data Protection
- Encrypted credential storage
- Secure profile management
- No hardcoded secrets
- Session isolation

### Anti-Detection Measures
- Human-like behavior simulation
- Random delays and mouse movements
- User agent rotation
- Viewport randomization
- Proxy rotation
- Cookie persistence

### Rate Limiting
- Intelligent backoff strategies
- Exponential retry delays
- Session management
- IP rotation on blocks

## 📈 Performance Metrics

### Success Indicators
- **Appointment Success Rate**: Target >90%
- **Average Response Time**: <3 seconds
- **Uptime**: >99%
- **Captcha Solve Rate**: >85%

### Monitoring Capabilities
- Real-time slot detection
- Booking attempt tracking
- Success/failure analytics
- Proxy performance monitoring
- Error rate analysis

## 🛠️ Architecture

### System Components
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Dashboard     │    │   API Server    │    │   Bot Engine    │
│   (React)       │◄──►│   (Flask)       │◄──►│   (Playwright)  │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   VFS Global    │
                       │   Website       │
                       └─────────────────┘
```

### Key Modules
- **VFS Bot Core**: Main automation logic
- **Profile Manager**: Multi-applicant handling
- **Captcha Handler**: Advanced captcha solving
- **Proxy Manager**: IP rotation and management
- **Logger**: Comprehensive logging system
- **Dashboard**: Web-based administration

## 🔧 Troubleshooting

### Common Issues

#### Bot Detected / Blank Page
- **IP Blocked**: If you see a completely white page for more than 30 seconds, your IP (or VPN IP) is likely blocked by Cloudflare.
- **Solution**: Change your VPN location to a different city or country, or try using a high-quality **Residential Proxy**.
- **Normal Mode**: The bot uses a persistent profile. If it's stuck, try deleting the `browser_profile` folder to start with a fresh session.
- **Headless Mode**: Set `headless = true` in `config.ini` to see if it bypasses certain detection, or `headless = false` to manually see what's happening.

#### Captcha Failures
- Switch to manual captcha mode
- Update captcha service API key
- Check captcha service credits
- Use fallback manual solving

#### Login Issues
- Verify VFS credentials
- Check for IP blocks
- Clear browser cookies
- Try different proxy

#### Appointment Not Found
- Verify country codes
- Check appointment center availability
- Adjust refresh intervals
- Monitor during peak hours

### Logs and Debugging
```bash
# Check application logs
tail -f logs/vfs_bot_*.log

# Check error logs
grep ERROR logs/vfs_bot_*.log

# Export logs for analysis
python -c "from vfs_appointment_bot.utils.vfs_logger import VFSLogger; logger = VFSLogger(); print(logger.export_logs('csv'))"
```

## 📞 Support

### Getting Help
1. Check the logs in `logs/` directory
2. Review configuration in `config/config.ini`
3. Test with sample profiles first
4. Check dashboard for real-time status

### Performance Optimization
- Use high-quality proxies
- Optimize refresh intervals
- Configure proper delays
- Monitor success rates

## ⚖️ Legal Notice

This tool is for educational and automation purposes only. Users are responsible for:
- Complying with VFS Global terms of service
- Respecting rate limits and fair usage policies
- Using automation responsibly and ethically
- Ensuring data privacy and security compliance

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Submit a pull request with detailed description

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

**Made with ❤️ for the Angolan community seeking visas to Brazil and Portugal**