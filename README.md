# Noise Offers Bot

Telegram bot tự động quét offers từ app Noise, tìm brand slideshow có CPM > $0.5.

## Tính năng
- 🔍 Scan slideshow brands từ Noise API
- 💰 Lọc brand CPM > $0.5/1000 views  
- 📊 Báo cáo earnings
- ⏰ Tự động chạy mỗi 60 phút qua cron

## Cài đặt

### 1. Cấu hình auth
```bash
cp auth.json.example auth.json
# Điền x-gs-token, x-device-id, supabase keys vào auth.json
```

### 2. Cấu hình Telegram
Sửa `TOKEN` và `CHAT_ID` trong `noise_cron.py`

### 3. Chạy
```bash
python3 noise_cron.py
```

## Cron job (Hermes Agent)
```bash
hermes cron create "every 1h" --script noise_cron.py --no-agent
```

## API Endpoints
- `api.gemstreak.com/api/app/offers` - Danh sách offers + payout
- `api.gemstreak.com/api/app/brands` - Thông tin brand
- `api.gemstreak.com/api/app/content/post` - Nội dung slideshow
- `esavypkvidvfvdqvcucx.supabase.co/rest/v1/offers` - Offers DB

## Tech Stack
- Python 3
- Telegram Bot API
- Hermes Agent (cron scheduler)
