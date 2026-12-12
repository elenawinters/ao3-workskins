import subprocess
import threading
import asyncio
import sys

async def nothing():
	while True:
		await asyncio.sleep(300)

class ThreadedSassMessenger(object):
	def __init__(self, daemon=True, timeout=None):
		self.timeout = timeout
		self.daemon = daemon
		self.pool = []

	def percentage_alive(self):
		return str((len([x.is_alive() for x in self.pool]) / len(self.pool)) * 100) + "%"

	def append(self, target, *args, **kwargs):
		self.pool.append(threading.Thread(target=target, daemon=self.daemon, args=args, kwargs=kwargs))

	def start(self):
		for x in self.pool:
			x.start()

	def join(self):
		for x in self.pool:
			x.join(timeout=self.timeout)

sass_files = [
	'.:.'
]

def log_child(p):
	for line in p.stdout:
		if line == b'Sass is watching for changes. Press Ctrl-C to stop.\n': continue
		if line == b'\n': continue
		print(line.decode("utf-8"), end='')

if __name__ == '__main__':
	print('Building Sass files')
	children = []
	for entry in sass_files:
		comm = ['sass', '--no-source-map', '--watch']
		if type(entry) == str:
			comm.append(entry)
		else:
			comm += [x for x in entry if x is not None]
		print(comm)

		if sys.platform != 'win32':
			comm = ' '.join(comm)

		children.append(subprocess.Popen(comm, shell=True, stdout=subprocess.PIPE))

	sass_manager = ThreadedSassMessenger(timeout=4)
	for child in children:
		sass_manager.append(log_child, child)
	sass_manager.start()
	asyncio.run(nothing())
	sass_manager.join()
