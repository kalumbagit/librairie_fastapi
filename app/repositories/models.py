from sqlalchemy import Column, Integer, String, Text, Float, Boolean, Date, ForeignKey, Table,DateTime
from sqlalchemy.orm import relationship
from app.infrastructure.database import Base
from datetime import datetime

# Table d'association many-to-many entre document et tag
document_tag = Table(
    "document_tag",
    Base.metadata,
    Column("document_id", Integer, ForeignKey("documents.id")),
    Column("tag_id", Integer, ForeignKey("tags.id")),
)

class Collection(Base):
    __tablename__ = "collections"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(Text, nullable=True)
    slug = Column(String, unique=True, index=True)
    documents = relationship("Document", back_populates="collection")

class Author(Base):
    __tablename__ = "authors"
    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String)
    last_name = Column(String)
    bio = Column(Text, nullable=True)
    documents = relationship("Document", back_populates="author")

class Tag(Base):
    __tablename__ = "tags"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)
    documents = relationship("Document", secondary=document_tag, back_populates="tags")

class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    subtitle = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    cover_url = Column(String, nullable=True)
    pdf_url = Column(String, nullable=True)
    date_publication = Column(Date, nullable=True)
    pages = Column(Integer, nullable=True)
    isbn = Column(String, unique=True, nullable=True)
    language = Column(String, default="Français")
    publisher = Column(String, nullable=True)
    rating_avg = Column(Float, default=0.0)
    rating_count = Column(Integer, default=0)
    available = Column(Boolean, default=True)
    download_count = Column(Integer, default=0)
    view_count = Column(Integer, default=0)
    
    # Clés étrangères
    author_id = Column(Integer, ForeignKey("authors.id"))
    collection_id = Column(Integer, ForeignKey("collections.id"), nullable=True)
    
    # Relations
    author = relationship("Author", back_populates="documents")
    collection = relationship("Collection", back_populates="documents")
    tags = relationship("Tag", secondary=document_tag, back_populates="documents")



# Table d'association User <-> Role (many-to-many)
user_role = Table(
    "user_role",
    Base.metadata,
    Column("user_id", Integer, ForeignKey("users.id")),
    Column("role_id", Integer, ForeignKey("roles.id")),
)

class Role(Base):
    __tablename__ = "roles"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True)  # "admin", "user", "editor"
    description = Column(String, nullable=True)
    
    users = relationship("User", secondary=user_role, back_populates="roles")

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # Relation many-to-many avec rôles
    roles = relationship("Role", secondary=user_role, back_populates="users")

# Optionnel : table pour stocker les tokens JWT blacklistés (logout)
class TokenBlacklist(Base):
    __tablename__ = "token_blacklist"
    id = Column(Integer, primary_key=True, index=True)
    jti = Column(String, unique=True, index=True)  # JWT ID
    expires_at = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)