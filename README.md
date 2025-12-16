# Interactive Transliteration System for Marathi

**CSE 518: Human-Computer Interaction Course Project**  
Stony Brook University

## Overview

An interactive transliteration system that combines rule-based and LLM approaches to support Marathi text input on English keyboards. The system provides word-by-word suggestions with confidence scores and learns from user corrections within sessions.

## System Architecture

- **Frontend**: React-based UI for word-by-word transliteration
- **Backend**: Flask server with hybrid transliteration engine
- **LLM**: Llama 3.1 (8B) running locally via Ollama

## Prerequisites

- Python 3.8+
- Node.js 16+ and npm
- [Ollama](https://ollama.ai/) with Llama 3.1 model

### Install Ollama from https://ollama.ai/

### ollama pull llama3.1:8b

## Setup

### 1. Backend Setup

cd service

uv sync

uv run app.py

### 2. Frontend Setup

cd ui

npm install

npm run dev

### 3. Ollam start

ollama serve

All above components should be running in different terminals.

## Author: Limark Dcunha
