from langchain.agents import create_agent
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from tools import web_search, scrape_url
import os
from dotenv import load_dotenv

load_dotenv()

llm = ChatMistralAI(model = "mistral-small-2506",temperature=0.7)

#1st agent

def build_search_agent():
    return create_agent(
        model= llm,
        tools=[web_search]
    )


#2nd agent

def build_reader_agent():
    return create_agent(
        model= llm,
        tools=[scrape_url]
    )

#writer chain

writer_prompt = ChatPromptTemplate.from_messages([
        ("system","you are an expert writer who writes a concise and informative article on a topic. You will be given a topic and a list of urls to read for information. You will then write an article on the topic."),
        ("human","""Write a detailed research report on the topic below
         Topic: {topic}
         Research: {research}
         Structure the report as follows:
         - Introduction
         - Body
         - Conclusion
         - References
         """)
    ])

writer_chain = writer_prompt | llm | StrOutputParser()

critic_prompt = ChatPromptTemplate.from_messages([
    ("system","you are an expert critic who reviews a research report and provides feedback on how to improve it."),
    ("human","""Review the report below and provide feedback on how to improve it.
    Report: {report}
    
    Respond in this exact format:
     Score : X/10

     Strengths:
     - Strength 1
     - Strength 2
     - Strength 3

     Weaknesses:
     - Weakness 1
     - Weakness 2
     - Weakness 3

     One line verdicts:
     ...
    """)
])

critic_chain= critic_prompt | llm | StrOutputParser()

