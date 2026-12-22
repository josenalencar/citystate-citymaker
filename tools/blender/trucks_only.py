import os
D_ = os.path.dirname(os.path.abspath(__file__))
for f_ in ('base.py', 'trucks.py'): exec(open(os.path.join(D_, f_)).read())
