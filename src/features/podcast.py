import random

class PodcastGenerator:
    def __init__(self):
        self.host_name = "Alex"
        self.guest_name = "Jordan"
        
    def generate_script(self, topic, nodes):
        """
        Generate a dialogue script based on the topic and retrieved nodes.
        nodes: List of dicts with 'text' and 'cid' keys.
        """
        script = []
        
        # Intro
        script.append({
            "speaker": self.host_name,
            "text": f"Welcome back to the Knowledge Graph Podcast! Today, we're diving deep into '{topic}'."
        })
        script.append({
            "speaker": self.guest_name,
            "text": f"Hey {self.host_name}, great to be here! This is a fascinating subject."
        })
        
        # Body - Discussing nodes
        for i, node in enumerate(nodes[:3]): # Limit to top 3 for brevity
            speaker = self.guest_name if i % 2 == 0 else self.host_name
            text = node['text']
            
            # Add some conversational flavor
            intro_phrases = [
                "One key point is that",
                "Did you know that",
                "It's really interesting how",
                "Research suggests that",
                "Looking at the data,"
            ]
            phrase = random.choice(intro_phrases)
            
            script.append({
                "speaker": speaker,
                "text": f"{phrase} {text.lower()}."
            })
            
            # Acknowledgment from the other speaker
            other_speaker = self.host_name if speaker == self.guest_name else self.guest_name
            ack_phrases = [
                "That makes a lot of sense.",
                "Wow, I didn't think about it that way.",
                "Absolutely.",
                "Right, and that connects to so many other things."
            ]
            # Add occasional acknowledgment
            if random.random() > 0.5:
                script.append({
                    "speaker": other_speaker,
                    "text": random.choice(ack_phrases)
                })

        # Outro
        script.append({
            "speaker": self.host_name,
            "text": "Well, that's all the time we have for today. Thanks for tuning in!"
        })
        script.append({
            "speaker": self.guest_name,
            "text": "Thanks for having me, see you next time!"
        })
        
        return script

# Singleton
podcast_generator = PodcastGenerator()
