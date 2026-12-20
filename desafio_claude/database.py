# Conexão com o banco de dados SQLite
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.orm import declarative_base

# Endereço do banco: arquivo reservas.db na pasta de onde o servidor é rodado
SQLALCHEMY_DATABASE_URL = 'sqlite:///./reservas.db'

# engine é a conexão com o banco.
# check_same_thread=False: o FastAPI usa várias threads e o SQLite, por padrão, bloquearia isso
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={'check_same_thread': False})
# Cada SessionLocal() abre uma sessão, usada para ler e gravar.
# Nada é gravado até chamar commit()
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
# Classe base: toda classe que herdar dela vira uma tabela
Base = declarative_base()
