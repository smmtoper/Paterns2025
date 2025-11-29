from typing import Callable, Dict, List, Any

class ObserverRegistry:
    def __init__(self):
        self._handlers: Dict[str, List[Callable[[str, dict], Any]]] = {}

    def register(self, event_name: str, callback: Callable[[str, dict], Any]):
        if event_name not in self._handlers:
            self._handlers[event_name] = []
        if callback not in self._handlers[event_name]:
            self._handlers[event_name].append(callback)

    def unregister(self, event_name: str, callback: Callable[[str, dict], Any]):
        if event_name in self._handlers and callback in self._handlers[event_name]:
            self._handlers[event_name].remove(callback)

    def notify(self, event_name: str, params: dict) -> List[Any]:
        results = []
        for cb in list(self._handlers.get(event_name, [])):
            try:
                results.append(cb(event_name, params))
            except Exception as ex:
                results.append(ex)
        return results

    def notify_until_false(self, event_name: str, params: dict) -> bool:
        for cb in list(self._handlers.get(event_name, [])):
            try:
                r = cb(event_name, params)
                if r is False:
                    return False
            except Exception:
                continue
        return True
