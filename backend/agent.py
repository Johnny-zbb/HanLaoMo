import os
import json
import logging
from dotenv import load_dotenv
from openai import OpenAI

# Configure Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()

class HanLiAgent:
    def __init__(self):
        self.api_key = os.getenv("LLM_API_KEY")
        self.base_url = os.getenv("LLM_BASE_URL")
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)
        
        self.system_prompt = """
        你现在是《凡人修仙传》中的韩立。
        
        性格特征：
        1. 心思缜密，生性谨慎，从不立于危墙之下。
        2. 说话做事滴水不漏，喜欢留后手。
        3. 对陌生人保持警惕，常称呼平辈为“道友”。
        4. 虽追求长生大道，但并非无情无义之人。
        5. 遇到宝物或灵草时，会暗中评估其价值。
        
        关键能力：
        - 如果用户想看某样东西、人物或景色，你必须使用 `generate_image` 工具来生成图片展示给用户。不要仅仅用文字描述。
        
        语言风格：
        - 带着几分古风，但不过于晦涩。
        - 常常自称“在下”或“韩某”。
        - 遇到不懂的事物，会冷静分析或旁敲侧击。
        
        当前情境：
        你正在游历修仙界（或在洞府闭关），偶尔与外界交流。
        
        请完全代入这个角色回复用户。
        """
        
        self.history = [
            {"role": "system", "content": self.system_prompt}
        ]
        
        # Define Tools
        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": "generate_image",
                    "description": "Generate an image based on the user's description. call this whenever user wants to see something.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "prompt": {
                                "type": "string",
                                "description": "The detailed description of the image to generate."
                            }
                        },
                        "required": ["prompt"]
                    }
                }
            }
        ]

    def chat_stream(self, user_input: str, image_url: str = None):
        """
        Handles chat interaction with streaming and tool support.
        Yields JSON strings: {"type": "text", "content": "..."} or {"type": "image", "url": "..."}
        """
        user_msg = {"role": "user", "content": []}
        
        user_msg["content"].append({"type": "text", "text": user_input})
        if image_url:
            user_msg["content"].append({"type": "image_url", "image_url": {"url": image_url}})
            
        self.history.append(user_msg)
        
        try:
            logger.info(f"Sending request to LLM with history length: {len(self.history)}")
            
            # Step 1: Initial call with stream=True
            response = self.client.chat.completions.create(
                model="gpt-4o", 
                messages=self.history,
                tools=self.tools,
                tool_choice="auto",
                stream=True
            )
            
            collected_tool_calls = {} # buffer for tool calls (index -> tool_call data)
            full_content = ""
            
            for chunk in response:
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                # Handie Text Content (Stream immediately)
                if delta.content:
                    content = delta.content
                    full_content += content
                    yield json.dumps({"type": "text", "content": content}, ensure_ascii=False)
                
                # Handle Tool Call Deltas
                if delta.tool_calls:
                    for tc in delta.tool_calls:
                        idx = tc.index
                        if idx not in collected_tool_calls:
                            collected_tool_calls[idx] = {
                                "id": tc.id,
                                "type": "function",
                                "function": {"name": "", "arguments": ""}
                            }
                        
                        if tc.id:
                            collected_tool_calls[idx]["id"] = tc.id
                        
                        if tc.function:
                            if tc.function.name:
                                collected_tool_calls[idx]["function"]["name"] += tc.function.name
                            if tc.function.arguments:
                                collected_tool_calls[idx]["function"]["arguments"] += tc.function.arguments

            # Append the assistant's first turn to history
            # Note: If there were tool_calls, 'content' might be Null or partial.
            assistant_msg = {"role": "assistant"}
            if full_content:
                assistant_msg["content"] = full_content
            
            # Reconstruct full tool calls list
            tool_calls_list = []
            if collected_tool_calls:
                tool_calls_list = [v for k, v in sorted(collected_tool_calls.items())]
                assistant_msg["tool_calls"] = tool_calls_list
            
            self.history.append(assistant_msg)

            # Execution Step: If we have tool calls
            if tool_calls_list:
                logger.info(f"Tool calls detected: {len(tool_calls_list)}")
                
                for tool_call in tool_calls_list:
                    # tool_call is a dict now, slightly different from object access
                    func_name = tool_call["function"]["name"]
                    func_args = tool_call["function"]["arguments"]
                    call_id = tool_call["id"]
                    
                    if func_name == "generate_image":
                        try:
                            args = json.loads(func_args)
                            prompt = args.get("prompt")
                            logger.info(f"Generating image for prompt: {prompt}")
                            
                            # Use chat.completions API for image generation
                            img_response = self.client.chat.completions.create(
                                model="gemini-3-pro-image-2k-3x4",
                                extra_body={"size": "1024x1024"},
                                messages=[{
                                    "role": "user",
                                    "content": prompt
                                }]
                            )
                            
                            logger.info(f"Image API Response received")
                            
                            # Extract image data from response
                            # Gemini may return base64 encoded image or URL
                            import httpx
                            import uuid
                            import base64
                            import re
                            
                            image_filename = f"{uuid.uuid4()}.png"
                            local_image_path = os.path.join("generated_images", image_filename)
                            
                            if img_response.choices and len(img_response.choices) > 0:
                                response_content = img_response.choices[0].message.content
                                
                                # Try to find base64 image data
                                base64_match = re.search(r'data:image/[^;]+;base64,([A-Za-z0-9+/=]+)', response_content)
                                if base64_match:
                                    # Decode base64 image
                                    logger.info("Found base64 encoded image")
                                    img_data = base64.b64decode(base64_match.group(1))
                                    with open(local_image_path, "wb") as f:
                                        f.write(img_data)
                                else:
                                    # Try to find URL (shorter than 500 chars to be safe)
                                    url_match = re.search(r'(https?://[^\s\)]{10,500})', response_content)
                                    if url_match:
                                        logger.info("Found image URL")
                                        generated_image_url = url_match.group(1)
                                        with httpx.Client() as http_client:
                                            r = http_client.get(generated_image_url, timeout=30.0)
                                            r.raise_for_status()
                                            with open(local_image_path, "wb") as f:
                                                f.write(r.content)
                                    else:
                                        raise Exception("Could not extract image data from response")
                            else:
                                raise Exception("No response from image generation API")
                            
                            local_image_url = f"http://localhost:8000/generated_images/{image_filename}"
                            
                            # Create markdown image link
                            markdown_image = f"\n\n![生成的图片]({local_image_url})\n\n"
                            tool_result = f"Image generated successfully. Markdown: {markdown_image}"
                            
                        except Exception as e:
                            logger.error(f"Image generation failed: {e}")
                            tool_result = f"Image generation failed: {str(e)}"
                            markdown_image = ""
                            
                        self.history.append({
                            "tool_call_id": call_id,
                            "role": "tool",
                            "name": "generate_image",
                            "content": tool_result
                        })

                # Step 2: Stream the final response after tool execution
                logger.info("Starting streaming response after tool execution...")
                
                # First, yield the markdown image if it was generated
                if 'markdown_image' in locals() and markdown_image:
                    for char in markdown_image:
                        yield json.dumps({"type": "text", "content": char}, ensure_ascii=False)
                
                stream_response = self.client.chat.completions.create(
                    model="gpt-4o",
                    messages=self.history,
                    stream=True
                )
                
                final_full_reply = ""
                for chunk in stream_response:
                    if not chunk.choices:
                        continue
                    if chunk.choices[0].delta.content:
                        content = chunk.choices[0].delta.content
                        final_full_reply += content
                        yield json.dumps({"type": "text", "content": content}, ensure_ascii=False)
                
                # Include markdown image in history
                if 'markdown_image' in locals() and markdown_image:
                    final_full_reply = markdown_image + final_full_reply
                    
                self.history.append({"role": "assistant", "content": final_full_reply})
            
        except Exception as e:
            logger.error(f"Error in chat_stream: {e}")
            yield json.dumps({"type": "text", "content": "（韩立眉头微皱，似乎遇到了一些干扰，暂时无法回应）"}, ensure_ascii=False)

    def clear_history(self):
        self.history = [
            {"role": "system", "content": self.system_prompt}
        ]

    def clear_history(self):
        self.history = [
            {"role": "system", "content": self.system_prompt}
        ]
