"""Quick status check for the Defect Diagnostic Engine setup."""
import sys
import importlib.util

def check_package(package_name, display_name=None):
    """Check if a package is installed."""
    display = display_name or package_name
    spec = importlib.util.find_spec(package_name)
    if spec is not None:
        print(f"✓ {display}")
        return True
    else:
        print(f"✗ {display} - NOT INSTALLED")
        return False

print("=" * 60)
print("DEFECT DIAGNOSTIC ENGINE - SETUP STATUS CHECK")
print("=" * 60)

print("\n📦 Core Dependencies:")
core_packages = [
    ("pydantic", "Pydantic"),
    ("numpy", "NumPy"),
    ("torch", "PyTorch"),
    ("PIL", "Pillow"),
]

print("\n🔍 Vision Libraries:")
vision_packages = [
    ("ultralytics", "Ultralytics (YOLOv8)"),
    ("cv2", "OpenCV"),
]

print("\n🧠 RAG & Embeddings:")
rag_packages = [
    ("sentence_transformers", "Sentence Transformers"),
    ("faiss", "FAISS"),
]

print("\n🤖 LangChain & Agent:")
agent_packages = [
    ("langchain", "LangChain"),
    ("langchain_community", "LangChain Community"),
    ("langchain_openai", "LangChain OpenAI"),
    ("langgraph", "LangGraph"),
]

print("\n🌐 API & UI:")
api_packages = [
    ("fastapi", "FastAPI"),
    ("uvicorn", "Uvicorn"),
    ("gradio", "Gradio"),
]

print("\n🔑 LLM Providers:")
llm_packages = [
    ("openai", "OpenAI"),
    ("anthropic", "Anthropic"),
    ("google.generativeai", "Google Generative AI"),
]

all_packages = (
    core_packages + vision_packages + rag_packages + 
    agent_packages + api_packages + llm_packages
)

installed = 0
total = len(all_packages)

for section_name, packages in [
    ("Core Dependencies", core_packages),
    ("Vision Libraries", vision_packages),
    ("RAG & Embeddings", rag_packages),
    ("LangChain & Agent", agent_packages),
    ("API & UI", api_packages),
    ("LLM Providers", llm_packages),
]:
    print(f"\n{section_name}:")
    for pkg_name, display_name in packages:
        if check_package(pkg_name, display_name):
            installed += 1

print("\n" + "=" * 60)
print(f"SUMMARY: {installed}/{total} packages installed")
print("=" * 60)

if installed == total:
    print("\n✅ All dependencies installed! Ready to proceed.")
    print("\nNext steps:")
    print("1. Run: python scripts\\ingest_docs.py")
    print("2. Run: python scripts\\verify_setup.py")
    print("3. Launch: python frontend\\app.py")
else:
    print(f"\n⚠️  {total - installed} packages still need to be installed.")
    print("\nRun: pip install -r requirements.txt")
