import argparse
from huggingface_hub import snapshot_download

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--output',required=True);args=parser.parse_args()
    snapshot_download('facebook/sam-3d-body-vith',local_dir=args.output,
        allow_patterns=['model.ckpt','model_config.yaml','assets/*','LICENSE'],max_workers=2)
