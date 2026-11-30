from datasets import load_dataset

df = load_dataset("adeshkin/yandex-russian-khakas-test-benchmark", split="train", token='').to_pandas()
df.to_csv('/home/adeshkin/Downloads/yandex-russian-khakas-test-benchmark.csv')