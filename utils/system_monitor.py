import psutil
import platform
import time
from utils.logger import logger

class SysMonitor:
    """Monitor tático de recursos de hardware (CPU, RAM, Temperatura)."""

    def __init__(self):
        self.os_name = platform.system()
        logger.info(f"Monitor de sistema inicializado para: {self.os_name}")

    def get_cpu_usage(self):
        """Retorna a porcentagem de uso da CPU (média de todos os núcleos)."""
        # interval=1 garante uma leitura mais precisa
        return psutil.cpu_percent(interval=0.1)

    def get_ram_usage(self):
        """Retorna a porcentagem de uso da memória RAM."""
        return psutil.virtual_memory().percent

    def get_ram_available(self):
        """Retorna a RAM livre em GB."""
        free_bytes = psutil.virtual_memory().available
        return round(free_bytes / (1024 ** 3), 2)

    def get_temperature(self):
        """
        Tenta ler a temperatura do hardware.
        Nota: Em alguns ambientes (como VMs ou Termux sem root), 
        pode não estar disponível.
        """
        try:
            temps = psutil.sensors_temperatures()
            if not temps:
                return "N/A"
            
            # Tenta encontrar o sensor principal (geralmente 'coretemp' ou 'cpu_thermal')
            for name, entries in temps.items():
                for entry in entries:
                    return f"{entry.current}°C"
        except Exception:
            return "N/A"
        return "N/A"

    def get_stats(self):
        """Agrega todas as estatísticas em um dicionário para as interfaces."""
        return {
            "cpu": self.get_cpu_usage(),
            "ram": self.get_ram_usage(),
            "ram_free_gb": self.get_ram_available(),
            "temp": self.get_temperature(),
            "platform": self.os_name
        }

    def log_system_status(self):
        """Emite um alerta no log se os recursos estiverem críticos."""
        stats = self.get_stats()
        if stats['cpu'] > 90:
            logger.warning(f"Alerta de Sobrecarga: CPU em {stats['cpu']}%!")
        if stats['ram'] > 85:
            logger.warning(f"Alerta de Memória: RAM em {stats['ram']}%!")
        
        logger.info(f"Status: CPU {stats['cpu']}% | RAM {stats['ram']}% | Temp {stats['temp']}")