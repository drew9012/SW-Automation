from openai import OpenAI
from dotenv import load_dotenv
import os
import json
import pandas as pd
from datetime import datetime
import ast
import inspect

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
client = OpenAI(api_key=api_key)

def extract_functions_from_file(file_path):
    """파일에서 함수들을 추출"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # AST로 파싱해서 함수 찾기
        tree = ast.parse(content)
        functions = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # 함수의 시작과 끝 라인 찾기
                start_line = node.lineno - 1
                end_line = node.end_lineno if hasattr(node, 'end_lineno') else start_line + 10
                
                lines = content.split('\n')
                func_code = '\n'.join(lines[start_line:end_line])
                
                functions.append({
                    'name': node.name,
                    'code': func_code,
                    'docstring': ast.get_docstring(node) or ''
                })
        
        return functions, content
    except Exception as e:
        print(f"❌ 파일 읽기 오류: {e}")
        return [], ""

def get_user_input_multiline(prompt):
    """여러 줄 입력을 받는 함수"""
    print(prompt)
    print("(입력을 마치려면 빈 줄에서 Ctrl+D를 누르거나 END를 입력하세요)")
    lines = []
    try:
        while True:
            line = input()
            if line.strip().upper() == 'END':
                break
            lines.append(line)
    except EOFError:
        pass
    return '\n'.join(lines)

print("🧪 개선된 Hypothesis + Pytest 테스트 생성기")
print("=" * 60)

while True:
    print("\n📁 선택하세요:")
    print("1. Python 파일에서 함수 불러오기 (.py 파일)")
    print("2. 직접 코드 입력 (복사-붙여넣기 가능)")
    print("3. 종료")
    
    choice = input("선택 (1/2/3): ").strip()
    
    if choice == '3':
        print("종료합니다")
        break
    elif choice == '1':
        # 파일에서 함수 불러오기
        file_path = input("Python 파일 경로를 입력하세요: ").strip()
        if not os.path.exists(file_path):
            print("❌ 파일을 찾을 수 없습니다.")
            continue
            
        functions, full_content = extract_functions_from_file(file_path)
        
        if not functions:
            print("❌ 함수를 찾을 수 없습니다.")
            continue
            
        print(f"\n📋 발견된 함수들:")
        for i, func in enumerate(functions, 1):
            print(f"{i}. {func['name']}")
            if func['docstring']:
                print(f"   {func['docstring'][:50]}...")
        
        try:
            func_idx = int(input("테스트할 함수 번호를 선택하세요: ")) - 1
            if 0 <= func_idx < len(functions):
                selected_function = functions[func_idx]
                function_code = selected_function['code']
                function_purpose = selected_function['docstring'] or f"{selected_function['name']} 함수"
            else:
                print("❌ 잘못된 번호입니다.")
                continue
        except ValueError:
            print("❌ 숫자를 입력해주세요.")
            continue
            
    elif choice == '2':
        # 직접 입력
        print("\n▶ 테스트할 함수 코드를 입력하세요:")
        function_code = get_user_input_multiline("코드를 붙여넣고 새 줄에서 END를 입력하거나 Ctrl+D를 누르세요:")
        
        if not function_code.strip():
            print("❌ 코드가 입력되지 않았습니다.")
            continue
            
        function_purpose = input("\n▶ 함수의 목적을 간단히 설명해주세요: ").strip()
        
    else:
        print("❌ 1, 2, 3 중에서 선택해주세요.")
        continue
    
    # 기존 테스트 코드 입력 (선택사항)
    print("\n▶ 기존 테스트 코드가 있다면 입력하세요 (선택사항):")
    existing_test_code = get_user_input_multiline("기존 테스트 코드 (없으면 그냥 END):")
    if not existing_test_code.strip():
        existing_test_code = "없음"
    
    print(f"\n📋 선택된 함수:")
    print("=" * 40)
    print(function_code[:200] + "..." if len(function_code) > 200 else function_code)
    print("=" * 40)
    
    confirm = input("이 함수로 테스트를 생성하시겠습니까? (y/n): ").strip().lower()
    if confirm != 'y':
        continue

    # GPT 프롬프트 - Hypothesis 전략과 pytest 테스트 생성
    prompt = f"""
너는 Python 테스트 자동화 전문가야. Hypothesis와 pytest를 활용해서 property-based testing을 생성해줘.

## 테스트 대상 함수:
```python
{function_code}
```

## 기존 테스트 코드:
{existing_test_code}

## 함수 목적:
{function_purpose}

다음을 포함한 완전한 테스트 파일을 생성해줘:

1. **함수 정의 포함**: 테스트 파일에 원본 함수도 포함해서 바로 실행 가능하게
2. **Hypothesis strategies**: 함수 입력에 맞는 다양한 데이터 생성 전략  
3. **Property-based tests**: @given 데코레이터를 사용한 속성 기반 테스트 (max_examples=1000)
4. **Parametrized tests**: @pytest.mark.parametrize를 사용한 엣지 케이스 테스트
5. **Exception tests**: 예외 상황 테스트
6. **Performance tests**: 성능 관련 테스트 (필요한 경우)

중요: 모든 property-based 테스트에 @settings(max_examples=1000) 추가해줘.

테스트 파일 구조:
```python
import pytest
from hypothesis import given, strategies as st, settings

# 원본 함수 정의
{function_code}

# Hypothesis strategies
# ...

# Tests with @settings(max_examples=1000)
# ...
```

실행 가능한 완전한 Python 코드로 작성해줘.
"""

    print("\n🤖 GPT가 Hypothesis + pytest 테스트를 생성 중...")
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}]
    )

    gpt_output = response.choices[0].message.content.strip()
    print("\n" + "=" * 60)
    print("📋 생성된 테스트 코드:")
    print("=" * 60)
    print(gpt_output[:500] + "\n... (생성 완료)" if len(gpt_output) > 500 else gpt_output)
    print("\n" + "=" * 60)

    # 테스트 파일 저장
    try:
        print("\n💾 테스트 파일 저장 중...")
        
        # 코드 블록에서 Python 코드 추출
        if "```python" in gpt_output:
            test_code = gpt_output.split("```python")[-1].split("```")[0].strip()
        elif "```" in gpt_output:
            test_code = gpt_output.split("```")[1].strip()
        else:
            test_code = gpt_output

        # 현재 시간으로 파일명 생성
        now = datetime.now().strftime("%Y%m%d_%H%M%S")
        test_filename = f"test_hypothesis_{now}.py"
        
        # 테스트 파일 저장
        with open(test_filename, 'w', encoding='utf-8') as f:
            f.write(test_code)
        
        print(f"✅ 테스트 파일 저장 완료: {test_filename}")
        
        # Excel 분석 파일도 생성
        try:
            print("\n📊 테스트 분석 Excel 파일 생성 중...")
            
            # 함수 이름 추출 시도
            func_name = "unknown_function"
            if "def " in function_code:
                func_name = function_code.split("def ")[1].split("(")[0].strip()
            
            scenarios = [
                {
                    "test_type": "property-based",
                    "scenario": "Valid inputs with 1000 examples",
                    "strategy": "Hypothesis automatic data generation",
                    "purpose": "Comprehensive input validation with large sample size"
                },
                {
                    "test_type": "property-based", 
                    "scenario": "Invalid data types",
                    "strategy": "Generate non-expected input types",
                    "purpose": "Type validation and error handling"
                },
                {
                    "test_type": "parametrized",
                    "scenario": "Edge cases and boundary values",
                    "strategy": "Specific boundary value testing",
                    "purpose": "Test edge conditions and limits"
                },
                {
                    "test_type": "exception",
                    "scenario": "Exception handling",
                    "strategy": "Invalid inputs that should raise exceptions",
                    "purpose": "Verify proper error handling"
                }
            ]
            
            function_analysis = {
                "function_name": func_name,
                "source": "File" if choice == '1' else "Manual input",
                "test_examples": 1000,
                "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "test_file": test_filename
            }
            
            scenarios_df = pd.DataFrame(scenarios)
            analysis_df = pd.DataFrame([function_analysis])
            
            excel_filename = f"test_analysis_{now}.xlsx"
            with pd.ExcelWriter(excel_filename, engine='openpyxl') as writer:
                scenarios_df.to_excel(writer, sheet_name='Test_Scenarios', index=False)
                analysis_df.to_excel(writer, sheet_name='Function_Analysis', index=False)
            
            print(f"✅ 테스트 분석 Excel 저장 완료: {excel_filename}")
            
        except Exception as e:
            print(f"⚠️ Excel 분석 저장 실패: {e}")
        
        # 실행 가이드 출력
        print("\n🚀 테스트 실행 방법:")
        print("=" * 40)
        print("1. 테스트 실행:")
        print(f"   pytest {test_filename} -v --hypothesis-show-statistics")
        print("\n2. 더 자세한 정보:")
        print(f"   pytest {test_filename} -v -s --hypothesis-show-statistics")
        print("\n3. 특정 테스트만 실행:")
        print(f"   pytest {test_filename}::test_function_name -v")
        
    except Exception as e:
        print(f"❌ 파일 저장 중 오류 발생: {e}")
        print("디버깅을 위해 GPT 응답 내용:")
        print(repr(gpt_output[:500]))

    print("\n" + "=" * 60 + "\n")