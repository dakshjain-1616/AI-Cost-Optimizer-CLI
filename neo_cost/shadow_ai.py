"""
Shadow AI scanner module.
Analyzes DNS packet captures (pcap) to detect unauthorized AI API usage.
Maintains a database of known AI API domains and assigns risk scores.
"""

import os
import random
import struct
import time
import socket
from datetime import datetime
from pathlib import Path
from typing import Optional

from neo_cost.config import get_data_dir

# Known AI/LLM API domains for shadow AI detection
AI_API_DOMAINS = {
    # OpenAI
    "api.openai.com": {"provider": "OpenAI", "service": "ChatGPT/API", "risk": 8},
    "oaiusercontent.com": {"provider": "OpenAI", "service": "ChatGPT/API", "risk": 7},
    "openaiapi.com": {"provider": "OpenAI", "service": "ChatGPT/API", "risk": 9},
    "chatgpt.com": {"provider": "OpenAI", "service": "ChatGPT", "risk": 5},
    "cdn.openai.com": {"provider": "OpenAI", "service": "CDN", "risk": 3},

    # Anthropic
    "api.anthropic.com": {"provider": "Anthropic", "service": "Claude API", "risk": 8},
    "anthropic.com": {"provider": "Anthropic", "service": "Claude", "risk": 4},

    # Google
    "generativelanguage.googleapis.com": {"provider": "Google", "service": "Gemini API", "risk": 7},
    "aiplatform.googleapis.com": {"provider": "Google", "service": "Vertex AI", "risk": 6},

    # Groq
    "api.groq.com": {"provider": "Groq", "service": "Groq API", "risk": 7},
    "console.groq.com": {"provider": "Groq", "service": "Groq Console", "risk": 4},

    # DeepSeek
    "api.deepseek.com": {"provider": "DeepSeek", "service": "DeepSeek API", "risk": 8},
    "chat.deepseek.com": {"provider": "DeepSeek", "service": "DeepSeek Chat", "risk": 4},

    # Mistral
    "api.mistral.ai": {"provider": "Mistral", "service": "Mistral API", "risk": 7},
    "console.mistral.ai": {"provider": "Mistral", "service": "Mistral Console", "risk": 3},

    # Cohere
    "api.cohere.ai": {"provider": "Cohere", "service": "Cohere API", "risk": 7},
    "dashboard.cohere.com": {"provider": "Cohere", "service": "Cohere Dashboard", "risk": 3},

    # Meta (Llama)
    "llama-api.com": {"provider": "Meta", "service": "Llama API", "risk": 6},

    # HuggingFace
    "huggingface.co": {"provider": "HuggingFace", "service": "Model Hub", "risk": 3},
    "api-inference.huggingface.co": {"provider": "HuggingFace", "service": "Inference API", "risk": 5},

    # Replicate
    "api.replicate.com": {"provider": "Replicate", "service": "Replicate API", "risk": 7},

    # Perplexity
    "api.perplexity.ai": {"provider": "Perplexity", "service": "Perplexity API", "risk": 6},

    # Together AI
    "api.together.xyz": {"provider": "Together AI", "service": "Together API", "risk": 7},

    # Fireworks AI
    "api.fireworks.ai": {"provider": "Fireworks AI", "service": "Fireworks API", "risk": 6},

    # ElevenLabs
    "api.elevenlabs.io": {"provider": "ElevenLabs", "service": "ElevenLabs API", "risk": 5},

    # Stability AI
    "api.stability.ai": {"provider": "Stability AI", "service": "Stability API", "risk": 5},

    # Midjourney
    "api.midjourney.com": {"provider": "Midjourney", "service": "Midjourney API", "risk": 5},

    # Amazon Bedrock
    "bedrock-runtime.amazonaws.com": {"provider": "Amazon", "service": "Bedrock", "risk": 4},

    # Azure OpenAI
    "openai.azure.com": {"provider": "Microsoft", "service": "Azure OpenAI", "risk": 4},
}

COMMON_DOMAINS = {
    "google.com", "youtube.com", "facebook.com", "twitter.com", "x.com",
    "instagram.com", "linkedin.com", "reddit.com", "github.com", "gitlab.com",
    "stackoverflow.com", "amazon.com", "aws.amazon.com", "cloudflare.com",
    "microsoft.com", "apple.com", "zoom.us", "slack.com", "teams.microsoft.com",
    "notion.so", "atlassian.net", "docker.com", "npmjs.com", "pypi.org",
}


class ShadowAIScanner:
    """Scans DNS traffic for unauthorized AI API usage."""

    def __init__(self):
        self.data_dir = get_data_dir()
        self.sample_pcap_path = str(self.data_dir / "shadow_ai_sample.pcap")
        self.results = {
            "domains_found": [],
            "ai_domains": [],
            "total_queries": 0,
            "risk_score": 0,
            "summary": {},
        }

    def generate_sample_pcap(self, output_path: Optional[str] = None) -> str:
        """Generate a sample PCAP file with realistic DNS traffic including AI API domains."""
        if output_path:
            filepath = output_path
        else:
            filepath = self.sample_pcap_path

        # Create a minimal valid pcap file with DNS query packets
        # PCAP Global Header (24 bytes)
        # Magic number, version, timezone, sigfigs, snaplen, network (1=Ethernet)
        pcap_header = struct.pack(
            "<IHHIIII",
            0xa1b2c3d4,  # magic
            2, 4,  # version
            0,  # timezone
            0,  # sigfigs
            65535,  # snaplen
            1,  # network type (Ethernet)
        )

        # Simulated DNS queries to generate
        domain_queries = {
            "google.com": 15,
            "github.com": 8,
            "api.openai.com": 5,
            "stackoverflow.com": 6,
            "api.anthropic.com": 3,
            "slack.com": 4,
            "chatgpt.com": 7,
            "api.groq.com": 2,
            "api.deepseek.com": 3,
            "huggingface.co": 4,
            "api.mistral.ai": 2,
            "api.perplexity.ai": 2,
            "api.together.xyz": 1,
            "docs.python.org": 5,
            "pypi.org": 4,
            "api.elevenlabs.io": 2,
            "generativelanguage.googleapis.com": 3,
        }

        packets = bytearray()

        for domain, count in domain_queries.items():
            for _ in range(count):
                dns_query = self._build_dns_query(domain)
                packets.extend(dns_query)

        with open(filepath, "wb") as f:
            f.write(pcap_header)
            f.write(bytes(packets))

        return filepath

    def _build_dns_query(self, domain: str) -> bytes:
        """Build a minimal Ethernet+IP+UDP+DNS query packet."""
        # DNS query header (12 bytes) + question
        dns_id = random.randint(0, 65535)
        dns_flags = 0x0100  # standard query, recursion desired
        dns_header = struct.pack(">HHHHHH", dns_id, dns_flags, 1, 0, 0, 0)

        # DNS question
        dns_question = b""
        for part in domain.split("."):
            dns_question += bytes([len(part)]) + part.encode("ascii")
        dns_question += b"\x00"  # end of domain
        dns_question += struct.pack(">HH", 1, 1)  # QTYPE=A, QCLASS=IN

        dns_payload = dns_header + dns_question

        # UDP header (8 bytes)
        sport = random.randint(30000, 60000)
        dport = 53
        udp_len = 8 + len(dns_payload)
        udp_checksum = 0
        udp_header = struct.pack(">HHHH", sport, dport, udp_len, udp_checksum)

        # IP header (20 bytes)
        ip_version_ihl = 0x45
        ip_dscp = 0
        ip_total_len = 20 + 8 + len(dns_payload)
        ip_id = random.randint(0, 65535)
        ip_flags_offset = 0
        ip_ttl = 64
        ip_protocol = 17  # UDP
        ip_checksum = 0
        ip_src = socket.inet_aton("10.0.0.1")
        ip_dst = socket.inet_aton("8.8.8.8")

        ip_header = struct.pack(
            ">BBHHHBBH4s4s",
            ip_version_ihl, ip_dscp, ip_total_len, ip_id,
            ip_flags_offset, ip_ttl, ip_protocol, ip_checksum,
            ip_src, ip_dst,
        )

        # Ethernet header (14 bytes)
        eth_dst = bytes([0x00] * 6)
        eth_src = bytes([0x00] * 6)
        eth_type = struct.pack(">H", 0x0800)  # IPv4
        eth_header = eth_dst + eth_src + eth_type

        packet = eth_header + ip_header + udp_header + dns_payload

        # PCAP Packet Header (16 bytes) + packet data
        ts_sec = int(time.time())
        ts_usec = 0
        pkt_header = struct.pack(
            "<IIII", ts_sec, ts_usec, len(packet), len(packet)
        )

        return pkt_header + packet

    def scan_pcap(self, pcap_path: str) -> dict:
        """Scan a pcap file for AI API domain queries."""
        self.results = {
            "domains_found": [],
            "ai_domains": [],
            "total_queries": 0,
            "risk_score": 0,
            "summary": {},
            "scan_timestamp": datetime.utcnow().isoformat(),
        }

        domains_found = {}

        try:
            import dpkt

            with open(pcap_path, "rb") as f:
                try:
                    pcap = dpkt.pcap.Reader(f)
                except ValueError:
                    # Try pcapng format or fallback
                    f.seek(0)
                    try:
                        pcap = dpkt.pcapng.Reader(f)
                    except Exception:
                        return self._fallback_parse(pcap_path, domains_found)

                for ts, buf in pcap:
                    try:
                        eth = dpkt.ethernet.Ethernet(buf)
                        if isinstance(eth.data, dpkt.ip.IP):
                            ip = eth.data
                            if isinstance(ip.data, dpkt.udp.UDP):
                                udp = ip.data
                                if udp.dport == 53 or udp.sport == 53:
                                    try:
                                        dns = dpkt.dns.DNS(udp.data)
                                        for q in dns.qd:
                                            if hasattr(q, "name") and q.name:
                                                domain = q.name.lower().rstrip(".")
                                                domains_found[domain] = (
                                                    domains_found.get(domain, 0) + 1
                                                )
                                    except Exception:
                                        pass
                    except Exception:
                        continue

        except ImportError:
            # dpkt not available — use fallback parser
            return self._fallback_parse(pcap_path, domains_found)
        except FileNotFoundError:
            return {"error": f"File not found: {pcap_path}"}

        # Process found domains
        return self._process_domains(domains_found)

    def _fallback_parse(self, pcap_path: str, domains_found: dict) -> dict:
        """Fallback parser for pcap files when dpkt is unavailable or format is custom."""
        # Try to extract domain names from our generated pcap format
        try:
            with open(pcap_path, "rb") as f:
                data = f.read()

            # Skip pcap global header (24 bytes)
            pos = 24
            while pos < len(data):
                # Read packet header (16 bytes)
                if pos + 16 > len(data):
                    break
                pkt_ts_sec, pkt_ts_usec, pkt_len, orig_len = struct.unpack(
                    "<IIII", data[pos : pos + 16]
                )
                pos += 16

                if pos + pkt_len > len(data):
                    break

                # Extract DNS question from packet
                pkt_data = data[pos : pos + pkt_len]
                try:
                    # Skip eth (14) + IP (20) + UDP (8) = 42 bytes
                    dns_start = 42
                    if dns_start + 12 <= pos + pkt_len:
                        dns_data = pkt_data[dns_start:]
                        if len(dns_data) > 12:
                            # Parse DNS question section
                            q_ptr = 12  # skip DNS header
                            domain_parts = []
                            while q_ptr < len(dns_data):
                                label_len = dns_data[q_ptr]
                                if label_len == 0:
                                    break
                                if label_len > 63 or q_ptr + label_len + 1 >= len(dns_data):
                                    break
                                q_ptr += 1
                                domain_parts.append(
                                    dns_data[q_ptr : q_ptr + label_len].decode(
                                        "ascii", errors="ignore"
                                    )
                                )
                                q_ptr += label_len
                            if domain_parts:
                                domain = ".".join(domain_parts)
                                domains_found[domain] = domains_found.get(domain, 0) + 1
                except Exception:
                    pass
                pos += pkt_len

        except Exception:
            pass

        return self._process_domains(domains_found)

    def _process_domains(self, domains_found: dict) -> dict:
        """Process discovered domains against AI API database."""
        self.results["total_queries"] = sum(domains_found.values())

        ai_detected = []
        other_domains = []
        total_risk = 0

        for domain, count in sorted(
            domains_found.items(), key=lambda x: -x[1]
        ):
            info = AI_API_DOMAINS.get(domain)
            is_common = domain in COMMON_DOMAINS
            is_ai = info is not None

            entry = {
                "domain": domain,
                "query_count": count,
                "is_ai_api": is_ai,
                "is_common": is_common,
                "provider": info["provider"] if info else None,
                "service": info["service"] if info else None,
                "risk_score": info["risk"] if info else (0 if is_common else 1),
            }

            if is_ai:
                ai_detected.append(entry)
                total_risk += info["risk"] * (1 + count * 0.1)
            else:
                other_domains.append(entry)

        self.results["domains_found"] = ai_detected + other_domains
        self.results["ai_domains"] = ai_detected
        self.results["risk_score"] = round(total_risk, 1)

        # Generate summary
        self.results["summary"] = {
            "total_unique_domains": len(domains_found),
            "ai_api_domains_detected": len(ai_detected),
            "total_dns_queries": self.results["total_queries"],
            "ai_queries": sum(d["query_count"] for d in ai_detected),
            "total_risk_score": self.results["risk_score"],
            "risk_level": self._risk_level(total_risk),
            "top_ai_domains": [d["domain"] for d in ai_detected[:5]],
        }

        return self.results

    def _risk_level(self, score: float) -> str:
        """Categorize risk level."""
        if score >= 50:
            return "CRITICAL"
        elif score >= 25:
            return "HIGH"
        elif score >= 10:
            return "MEDIUM"
        elif score >= 1:
            return "LOW"
        return "NONE"

    def generate_sample_and_scan(self) -> dict:
        """Generate a sample pcap and scan it in one step."""
        self.generate_sample_pcap()
        return self.scan_pcap(self.sample_pcap_path)