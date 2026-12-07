from agents import build_search_agent, writer_chain , critic_chain, build_reader_agent

def run_research_pipeline(topic: str) -> dict:
    if not isinstance(topic, str) or not topic.strip() or len(topic) > 300:
        raise ValueError("Topic must contain between 1 and 300 characters.")

    state = {}

    #search agent working
    print("\n"+" ="*50)
    print("step1 - search agent is working...")
    print("="*50)

    search_agent = build_search_agent()
    search_result = search_agent.invoke(
        {"messages" : [("user", f"find recent, reliable and detailed information about {topic}")]}
    )

    state['search_result']= search_result['messages'][-1].content

    print("\n search result ", state['search_result'])

    #step -2 reader agent

    print ("\n"+" ="*50)
    print("step2 - reader agent is working...")
    print("="*50)


    reader_agent = build_reader_agent()
    reader_result = reader_agent.invoke({
        "messages" : [("user",
                       f"based on the followint search result about '{topic}', "
                       f"pick the most relevant URL and scrape it for deeper  content. \n\n"
                       f"search result : \n\n {state['search_result'][:8000]}")]

    })

    state['scraped_content'] = reader_result['messages'][-1].content

    print("\n scraped content : ", state['scraped_content'])

    #step -3 writer chain

    print("\n"+" ="*50)
    print("step3 - writer chain is working...")
    print("="*50)
    research_combined = (
        f"search result : \n {state['search_result']} \n\n"
        f"detailed scraped content : \n {state['scraped_content']}"
    )

    state['report'] = writer_chain.invoke({
        "topic" : topic,
        "research" : research_combined
    })

    

    print("\n final report  : ", state['report'])

    #step -4 critic chain

    print("\n"+" ="*50)
    print("step4 - critic chain is working...")
    print("="*50)

    state['feedback'] = critic_chain.invoke({
       "report":state['report']
    })

  

    print("\n critic content : ", state['feedback'])

    return state


if __name__ == "__main__":
    topic = input("\n enter a research topic : ")
    run_research_pipeline(topic)

