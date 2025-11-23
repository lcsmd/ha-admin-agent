"""
Home Assistant AI Admin Agent - SSH File Manager
Created by Lawrence C. Sullivan, M.D. (c) 2025
"""

import paramiko
from typing import Optional, List
import yaml
import io


class HAFileManager:
    def __init__(self, host: str, username: str, password: Optional[str] = None, 
                 key_path: Optional[str] = None, port: int = 22):
        self.host = host
        self.username = username
        self.password = password
        self.key_path = key_path
        self.port = port
        self.ssh_client = None
        self.sftp_client = None
    
    def connect(self):
        self.ssh_client = paramiko.SSHClient()
        self.ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        
        connect_kwargs = {
            "hostname": self.host,
            "port": self.port,
            "username": self.username,
        }
        
        if self.key_path:
            connect_kwargs["key_filename"] = self.key_path
        elif self.password:
            connect_kwargs["password"] = self.password
        else:
            raise ValueError("Either password or key_path must be provided")
        
        self.ssh_client.connect(**connect_kwargs)
        self.sftp_client = self.ssh_client.open_sftp()
    
    def disconnect(self):
        if self.sftp_client:
            self.sftp_client.close()
        if self.ssh_client:
            self.ssh_client.close()
    
    def read_file(self, remote_path: str) -> str:
        if not self.sftp_client:
            self.connect()
        
        with self.sftp_client.open(remote_path, 'r') as f:
            return f.read()
    
    def write_file(self, remote_path: str, content: str):
        if not self.sftp_client:
            self.connect()
        
        with self.sftp_client.open(remote_path, 'w') as f:
            f.write(content)
    
    def list_files(self, remote_dir: str) -> List[str]:
        if not self.sftp_client:
            self.connect()
        
        return self.sftp_client.listdir(remote_dir)
    
    def file_exists(self, remote_path: str) -> bool:
        if not self.sftp_client:
            self.connect()
        
        try:
            self.sftp_client.stat(remote_path)
            return True
        except IOError:
            return False
    
    def read_yaml(self, remote_path: str) -> dict:
        content = self.read_file(remote_path)
        return yaml.safe_load(content)
    
    def write_yaml(self, remote_path: str, data: dict):
        content = yaml.dump(data, default_flow_style=False, sort_keys=False)
        self.write_file(remote_path, content)
    
    def get_automations_from_file(self, config_path: str = "/config/automations.yaml") -> List[dict]:
        try:
            data = self.read_yaml(config_path)
            return data if isinstance(data, list) else []
        except Exception:
            return []
    
    def save_automations_to_file(self, automations: List[dict], config_path: str = "/config/automations.yaml"):
        self.write_yaml(config_path, automations)
    
    def add_automation_to_file(self, automation: dict, config_path: str = "/config/automations.yaml") -> dict:
        automations = self.get_automations_from_file(config_path)
        
        if 'id' not in automation:
            existing_ids = [a.get('id') for a in automations if a.get('id')]
            numeric_ids = [int(id_val) for id_val in existing_ids if str(id_val).isdigit()]
            automation['id'] = str(max(numeric_ids, default=0) + 1)
        
        automations.append(automation)
        self.save_automations_to_file(automations, config_path)
        
        return automation
    
    def update_automation_in_file(self, automation_id: str, updates: dict, 
                                   config_path: str = "/config/automations.yaml") -> Optional[dict]:
        automations = self.get_automations_from_file(config_path)
        
        for i, auto in enumerate(automations):
            if auto.get('id') == automation_id:
                automations[i].update(updates)
                self.save_automations_to_file(automations, config_path)
                return automations[i]
        
        return None
    
    def delete_automation_from_file(self, automation_id: str, 
                                     config_path: str = "/config/automations.yaml") -> bool:
        automations = self.get_automations_from_file(config_path)
        original_length = len(automations)
        
        automations = [a for a in automations if a.get('id') != automation_id]
        
        if len(automations) < original_length:
            self.save_automations_to_file(automations, config_path)
            return True
        
        return False
    
    def execute_command(self, command: str) -> tuple[str, str]:
        if not self.ssh_client:
            self.connect()
        
        stdin, stdout, stderr = self.ssh_client.exec_command(command)
        return stdout.read().decode(), stderr.read().decode()
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
