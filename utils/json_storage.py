# Copyright (c) 2025 devgagan : https://github.com/devgaganin.  
# Licensed under the GNU General Public License v3.0.  
# See LICENSE file in the repository root for full license text.

import json
import os
import asyncio
import aiofiles
from datetime import datetime
from typing import Dict, Any, Optional

class JsonStorage:
    def __init__(self, data_dir="data"):
        self.data_dir = data_dir
        self.users_file = os.path.join(data_dir, "users.json")
        self.premium_users_file = os.path.join(data_dir, "premium_users.json")
        self.statistics_file = os.path.join(data_dir, "statistics.json")
        self.redeem_codes_file = os.path.join(data_dir, "redeem_codes.json")
        
        # Create data directory if it doesn't exist
        os.makedirs(data_dir, exist_ok=True)
        
        # Initialize files if they don't exist
        self._init_file(self.users_file)
        self._init_file(self.premium_users_file)
        self._init_file(self.statistics_file)
        self._init_file(self.redeem_codes_file)
    
    def _init_file(self, file_path):
        if not os.path.exists(file_path):
            with open(file_path, 'w') as f:
                json.dump({}, f)
    
    async def _read_json(self, file_path):
        async with aiofiles.open(file_path, 'r') as f:
            content = await f.read()
            return json.loads(content) if content else {}
    
    async def _write_json(self, file_path, data):
        async with aiofiles.open(file_path, 'w') as f:
            await f.write(json.dumps(data, indent=2, default=str))
    
    async def update_user(self, user_id, data):
        users = await self._read_json(self.users_file)
        user_id_str = str(user_id)
        
        if user_id_str not in users:
            users[user_id_str] = {}
        
        users[user_id_str].update(data)
        users[user_id_str]["updated_at"] = datetime.now()
        
        await self._write_json(self.users_file, users)
    
    async def get_user(self, user_id):
        users = await self._read_json(self.users_file)
        return users.get(str(user_id))
    
    async def get_user_key(self, user_id, key, default=None):
        user_data = await self.get_user(user_id)
        return user_data.get(key, default) if user_data else default
    
    async def update_premium_user(self, user_id, subscription_start, subscription_end):
        premium_users = await self._read_json(self.premium_users_file)
        user_id_str = str(user_id)
        
        premium_users[user_id_str] = {
            "user_id": user_id,
            "subscription_start": subscription_start,
            "subscription_end": subscription_end,
            "expireAt": subscription_end
        }
        
        await self._write_json(self.premium_users_file, premium_users)
    
    async def get_premium_user(self, user_id):
        premium_users = await self._read_json(self.premium_users_file)
        return premium_users.get(str(user_id))
    
    async def is_premium_user(self, user_id):
        user = await self.get_premium_user(user_id)
        if user and "subscription_end" in user:
            now = datetime.now()
            subscription_end = datetime.fromisoformat(user["subscription_end"]) if isinstance(user["subscription_end"], str) else user["subscription_end"]
            return now < subscription_end
        return False
    
    async def update_statistics(self, stats_data):
        stats = await self._read_json(self.statistics_file)
        stats.update(stats_data)
        await self._write_json(self.statistics_file, stats)
    
    async def get_statistics(self):
        return await self._read_json(self.statistics_file)
    
    async def save_redeem_code(self, code, data):
        codes = await self._read_json(self.redeem_codes_file)
        codes[code] = data
        await self._write_json(self.redeem_codes_file, codes)
    
    async def get_redeem_code(self, code):
        codes = await self._read_json(self.redeem_codes_file)
        return codes.get(code)
    
    async def remove_redeem_code(self, code):
        codes = await self._read_json(self.redeem_codes_file)
        if code in codes:
            del codes[code]
            await self._write_json(self.redeem_codes_file, codes)
            return True
        return False

# Global storage instance
storage = JsonStorage()
