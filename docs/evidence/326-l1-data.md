# Evidence for #326: the L1 data

`data/` is git-ignored, so this file holds the commands of #326 that changed or checked it, with
their outputs, unchanged. All commands ran from the repo root on commit
`68a8d9f5ab651fb1ea07b8076061cb5a22b23b74` (the commit that renamed `experiments/L.json` to
`experiments/L1.json`), on 2026-11-30 UTC. The scratchpad path of the sha256 lists is shortened
to `$S` below.

## 1. Before the rename

```
$ git rev-parse HEAD
68a8d9f5ab651fb1ea07b8076061cb5a22b23b74

$ date -u +%Y-%m-%dT%H:%M:%SZ
2026-11-30T08:06:31Z

$ ls -d data/experiments/L data/experiments/L/seed* data/experiments/L1 2>&1 || true
ls: cannot access 'data/experiments/L1': No such file or directory
data/experiments/L
data/experiments/L/seed0
data/experiments/L/seed1
data/experiments/L/seed2
data/experiments/L/seed3

$ ls data/agents
bc
cql
long-s11-seed0
long-s11-seed1
long-s11-seed2
long-s11-seed3
planner
ppo-online
selfplay

$ (cd data/experiments/L && find seed0 seed1 seed2 seed3 -type f | sort | xargs sha256sum) > $S/sha_before.txt; wc -l < $S/sha_before.txt; sha256sum < $S/sha_before.txt
108
8f1ece62670ec13137c98140fdda9256c70ae24795595c28891b50e9b10aa14a  -

$ for k in 0 1 2 3; do python3 -c "import json,sys; print(sys.argv[1], json.load(open(sys.argv[1]))[\"config\"][\"id\"])" data/experiments/L/seed$k/config.json; done
data/experiments/L/seed0/config.json L
data/experiments/L/seed1/config.json L
data/experiments/L/seed2/config.json L
data/experiments/L/seed3/config.json L

$ sha256sum data/agents/ppo-online/agent.json
4abfc761ad24dfaa7ff09a9a8a7d46e40090fd1cae31f82e7ddbceec46ab14dd  data/agents/ppo-online/agent.json

$ grep -h weights_sha256 data/agents/long-s11-seed*/agent.json
  "weights_sha256": "2b82e4210ec054d6563a9d1fab579e0863e08614ae5005ca75356a4edf06aa14",
  "weights_sha256": "50a3005d3658eaf698c7dd66c00945f585a2e2d3d79a05f884235f2def2a0859",
  "weights_sha256": "4afa6deacfe81a857d9d90df8afe7cd4d8b081d7a2d387304ea1c10259bd21bf",
  "weights_sha256": "1c5499faba02e89691bd77608b686275bf63ab41034166067421853768aace0b",

```

The sha256 of all 108 files of the four seed folders before the rename (`$S/sha_before.txt`,
paths relative to `data/experiments/L/`):

```
0959dac792eacfa0fc885707ba770f2349ef28236a9b6d7ff5014f347a07d6f8  seed0/checkpoints/step_1155072.zip
740797ec2c87333f08dc0d036c52c091f701f58ceffcc81abe626223879e317e  seed0/checkpoints/step_1347584.zip
166448b53798f612b7986fc45866c2b61e4092cb5495cc10cbd9b5603ae7a56d  seed0/checkpoints/step_1540096.zip
729a9d192f6af331c20c6d39f03402c1e9f3c4f7dd74b059004e11318b7dcfde  seed0/checkpoints/step_1732608.zip
816f149582cc743ef8f5e5fcf260c244e00a73e2b75e11891912e717e591eb38  seed0/checkpoints/step_1925120.zip
4b379e0eec8f87dac0faebcee833a8b9346d33b5c5da05b490243d2c3f7d0415  seed0/checkpoints/step_192512.zip
6f6c0c7470f936b1a3b2734a6672d22acb40f1e9858942fdb9d73f7a98c262e6  seed0/checkpoints/step_2117632.zip
3ac9ed52d12d7a698cf9cf1fd2b2248d03d4c68c8d14643733266431ff80f3af  seed0/checkpoints/step_2310144.zip
706656dc13a711da0997792691627acd7ba8983e1f343677ae22e91f0a05f34d  seed0/checkpoints/step_2502656.zip
0f5ba41ede6302a972699260df25cdbe1ea99c1154f2c6c027a68c8071aa638b  seed0/checkpoints/step_2695168.zip
6c2fc1b58c3ae465492df0729b72867ca7a30d81bc66431e8f92099f5fedaa13  seed0/checkpoints/step_2887680.zip
0056bbbeda27915ec3c740c8a8a138ec7e51e98647c89cc153b7b20d5953085b  seed0/checkpoints/step_3080192.zip
7ee71855adf1c78a3e36476be72bdb9e4f101d0430f03bf1f99d96508e95bc94  seed0/checkpoints/step_3272704.zip
547a994e87048b0e5a5c03ef3c66657c195410aa5c9eca5035da5f8580a6be8a  seed0/checkpoints/step_3465216.zip
a6245bf41889e4bfd01f76b2297516fbcc9357d942234cbe1ad826f31bdb1dff  seed0/checkpoints/step_3657728.zip
881ed7b7ab64b5ff85ab3b2110a2e5750fdee3fe9fdad94467705e4d1e32d215  seed0/checkpoints/step_3850240.zip
4165797f9b2d815a4b52833a6e4f0532be7b39a412b16be1568c6d62e89ce134  seed0/checkpoints/step_385024.zip
035110fb7f81991995621703f364bc456e627dc204fea0a639d744bf3d12fb7c  seed0/checkpoints/step_4042752.zip
2b82e4210ec054d6563a9d1fab579e0863e08614ae5005ca75356a4edf06aa14  seed0/checkpoints/step_4235264.zip
3dd2e7b321a435d2d4d2b2d58f76e9a153554e7d45c93d6e03e0d0140394201d  seed0/checkpoints/step_577536.zip
65be1903a4f33133238392a46ec19d4a2cfe663a1c08dbc947234eda3b69bb42  seed0/checkpoints/step_770048.zip
f39c0d3233211d62c13cb81a9552f1af35c58f63f66672b367475cbdfe87f6c6  seed0/checkpoints/step_962560.zip
6972990905ee299e005a66cfe2f6e9f095dbbac45a51cee3af60b64f11911954  seed0/config.json
382a7b89f7ea7cd919634dac1baa8eafc45c180eeaeb3cf4b1372e143819b9f8  seed0/done.json
01d9393a657c351ca50ee59da13ccb45fe58611e855b2efbe469c2a194434469  seed0/eval.csv
60192d80a0245f03ee6f3d1df22a399f0b08af35f9a9c2a4f4f2d776afb96004  seed0/final_eval.csv
02777e251438caf3d3b84a06dfbc5f2b0813122ce1826544eead7000cb2a359d  seed0/ppo.csv
c00470b5367a1d2e212057d3ef8d0e450a0eaba9af6f03ccfc3c9d9cb14e57df  seed1/checkpoints/step_1155072.zip
caa32cc50c481e68f3b48c8d3e9712c12d1bc6904a98cefe2651431e610e6909  seed1/checkpoints/step_1347584.zip
f3f06eeab0db2a3d100ffd425d0950eec2ff58b31cad6a26af2ca9e0fd2b4547  seed1/checkpoints/step_1540096.zip
6d6ddf1d13567a0b61ecd8953d79821a8e6100561dbcae68450d22d0e8fcb0ca  seed1/checkpoints/step_1732608.zip
2d06c84a896d62d4a63876f2d252d8610812d085617a97464dc69f1415467e6f  seed1/checkpoints/step_1925120.zip
7e0c9256b05e0fa21834a5deffc71bebd2c938a6ebb887032bfd4c724faa37c9  seed1/checkpoints/step_192512.zip
09a6ef347f028d4fae6f97b80b78191cc916cf6a7c565f7518280c525daac771  seed1/checkpoints/step_2117632.zip
9a40f79828f220909fe117daf082f151969d721ceead0429ec9bacf73a1827f2  seed1/checkpoints/step_2310144.zip
42eaaa6d3227929feaa7f1051c96f259204bad71cc9c993c2684288679827193  seed1/checkpoints/step_2502656.zip
b46dc0e890aed615863b1ed83b205b9121472da6a12969bbbe37a707234c62cc  seed1/checkpoints/step_2695168.zip
c543c1fcd299e360074c306d958150961bceaf157a08db1af5b9e6a2021e3246  seed1/checkpoints/step_2887680.zip
bf0b87cf349671afe2c03548999680021d04350f286ada2a9d8bac372da0bec3  seed1/checkpoints/step_3080192.zip
0e58292bac72189a058f5e600629e2fa68bcf8b66e33c00ed990b023cb544f1f  seed1/checkpoints/step_3272704.zip
03edf7ec9770db6305e7c8d52370c01df5934b30758429f90b2706b75391551c  seed1/checkpoints/step_3465216.zip
6396d8c35e14b5b870b21fe8a92d44283e1985f2ca6cec290c926c4eabaad650  seed1/checkpoints/step_3657728.zip
ef8268a49b5c9d64ac8d121d18c0d80100650060a69bc337d6bfbcc4fd089e9f  seed1/checkpoints/step_3850240.zip
72faf8449d1265aa5980bac7fab5b217ea159cf70f7ce4b959bab487d15dca30  seed1/checkpoints/step_385024.zip
02dbcd7c6c2966a346d683024b9cdb3bb19a6ae6c9b1605b66c6fed3ea66998a  seed1/checkpoints/step_4042752.zip
50a3005d3658eaf698c7dd66c00945f585a2e2d3d79a05f884235f2def2a0859  seed1/checkpoints/step_4235264.zip
25fb2f6d3853dfeef30f990d045dfc9477dad2f257974f241f9facd0182330d0  seed1/checkpoints/step_577536.zip
1f1fdf7ac89ab1d3eed6c162b6c802130ba9ba215268f1f164ee72f02c5a1dfb  seed1/checkpoints/step_770048.zip
c4404ee475c4b13b4f2cd87aef70bac0b1c3b24dc25c26a05d25d8f6771b64cf  seed1/checkpoints/step_962560.zip
b872424a19510ba55dd475d1103043a52a87fbd6fd50ee13d9db8353c6fb737c  seed1/config.json
923d4154daf1b770f7252531e3ad8639572c2d2f484be2d563c91f961ff8ca8e  seed1/done.json
c27df7ca7be64dc0241f455b6406b4859d9ba2943d329356cd96037879b07f03  seed1/eval.csv
364c0c3a61685589ebd7b0054434db64ae84f56acfe72be3e0fd8ad42147c8c7  seed1/final_eval.csv
303c920d7ae27c9c7dd7db441075ff7c52256dede8472181612d434670d442ea  seed1/ppo.csv
69a49903cf4deb45aa8e5791489f79fa5446105b0857d2be8d304f8d058cf658  seed2/checkpoints/step_1155072.zip
b2d474faf6be36d11f5db77c49928c79efea9cfc33f35d862eae011bce5598f9  seed2/checkpoints/step_1347584.zip
8e2aa91e5469c56982522c5874cc0bb496492acef297c69424c5bc99cc0fd7d5  seed2/checkpoints/step_1540096.zip
027301beaf9d1f7e9e5335631d82c224a0b03626c02c53c0fd91be4aed5789a3  seed2/checkpoints/step_1732608.zip
eca4ee46ae81524a464eb20ecf67b0faf2b26189e0e93a2bb0b54bfb0b884a76  seed2/checkpoints/step_1925120.zip
431268692e5c16882ff62284b2ef9f04c534a7b1da88296eecc19d292b88e1db  seed2/checkpoints/step_192512.zip
998645d18b904849d1d3dd94dd58d80affc88aa7def42076fe4b1d19006b7e7c  seed2/checkpoints/step_2117632.zip
3afb81485572811af356e36b65dce25c6afad124225adc2a6ad36967b9fa4ad6  seed2/checkpoints/step_2310144.zip
6779f70b308ba8e8e41a48bf5002064bd50000cb0e2e5d4cb76774390cfc703c  seed2/checkpoints/step_2502656.zip
839fb43f6f5867e2e7c65358132b401e82f0f8237511f8487d1533638ee784d0  seed2/checkpoints/step_2695168.zip
9cb03491361d21593a68911f1785bb4c31022195003bda65ccc5925dc7d66452  seed2/checkpoints/step_2887680.zip
ce52b02c3de3e3ae84840f9df67e069fb212b26b2e5436af20af84b98e3ace24  seed2/checkpoints/step_3080192.zip
b630bade2b4817b9b1ae628372c08f0c40fe63aed1702850de25501101775822  seed2/checkpoints/step_3272704.zip
24ab2684d926768b50353cc34232d194f208e1143e9618bfe9af0febe474e497  seed2/checkpoints/step_3465216.zip
dc97ad290b462e16e94ca1468e47dd1061c15f721d789483ec779a4cff5a315f  seed2/checkpoints/step_3657728.zip
651f61b6d9f6865e500cbd333be444038e8b38e2bdbba09ae706465565e4f458  seed2/checkpoints/step_3850240.zip
22fdb8bb53879e9eb52a90926343210508fc8eee469195678b855d5a3ceaca5e  seed2/checkpoints/step_385024.zip
788a448536b3bc52eaf5ef19309421899d11043381fb22a763fb43591088baed  seed2/checkpoints/step_4042752.zip
4afa6deacfe81a857d9d90df8afe7cd4d8b081d7a2d387304ea1c10259bd21bf  seed2/checkpoints/step_4235264.zip
f8699e026da4f21236307afeac8605f998881812f9541539b580ab63db22a61b  seed2/checkpoints/step_577536.zip
cc6c0c2242b58fae56f0231bac4eb20064538df63d42ea7940dcb8dd9687c776  seed2/checkpoints/step_770048.zip
d2dccf90dd0b90e064e222d88fd7ec601e3b97b3e4b779870cbe31057f1ae974  seed2/checkpoints/step_962560.zip
e3de5ce9fb44460228dc3d5b0a77e494dbe1e70afe6d8ffaaebebb0d9d118aa2  seed2/config.json
94a282d8c45cb92fc5480e0a49eeb928ee8cc601f38bfa3adf5433d12163ef24  seed2/done.json
895963a636aca4dbe2e4e90779de421465dfadbc8f5e04296c25f542fcfcf75e  seed2/eval.csv
7eb988fa2830b1d37ad6c6ad33579dd6cb9a5114dcc84eb4b3a4b29cafd2b266  seed2/final_eval.csv
62ef220e8938ff327acd45a058592bc7e0a615228f2a1afc5056c47494608da2  seed2/ppo.csv
1792f9a8afad14e9e4f875c91bea50708a5618048700013d5702fa97679e413d  seed3/checkpoints/step_1155072.zip
9fdc4bee383d39fbb892cb3b67e40cb3857fee408fa1ec013974f6c3296746e7  seed3/checkpoints/step_1347584.zip
27e1a72bd73c1bf3c4d87cec18b900a04f8167a69e42934af2b2cf2549c80cca  seed3/checkpoints/step_1540096.zip
d7ee012ea767ac2816cf3eb2a1a9998d34533c363bed4e7b2ee2c24c3b2ab714  seed3/checkpoints/step_1732608.zip
c982db806d3d00b7423f5e5551c7b47540198cb7227f699d1637783532a1fd2c  seed3/checkpoints/step_1925120.zip
e8ecf94337e159eb626a6813b44964b4b49d87bf1b651773de7a44bca538e7a7  seed3/checkpoints/step_192512.zip
eacb62f02ae62a17f9edbc62b59c4d7478b126d4e6654067916c138c629b3410  seed3/checkpoints/step_2117632.zip
b73511ba7a951f43d8fa8bbd65c579d4b8fe75703d98c49d3fd99ac8b08d0be4  seed3/checkpoints/step_2310144.zip
c3ae554ef622c83c51ec104355a39078b4a0e6e07d10e80da3c941c0dc41c9d7  seed3/checkpoints/step_2502656.zip
5ac18e2de5c2c2641dc3197b3bfa56bb0181dc010d363a260cb0fd0331348bcf  seed3/checkpoints/step_2695168.zip
6901c57a900e2b2dba46bf225be8b6c5a805584dfb8e71a07dfff6d2dbbf16b4  seed3/checkpoints/step_2887680.zip
16b5fe257587f6fbc050597582efd922a5a9bfcfc93ecf4bd142c44f3f95650c  seed3/checkpoints/step_3080192.zip
dd58e612ccdad1bf68e9e63be03692eed68858c38e2dd7f7435e3e627a606e7c  seed3/checkpoints/step_3272704.zip
2ceeb0731b6969b6eaa7cd16ddacc98635e41bb7d80254229db6e73b5d6a14ad  seed3/checkpoints/step_3465216.zip
77ed33ef41469add9c6eb624070260d1a96717dea9506bb424e3c2aee20e5e79  seed3/checkpoints/step_3657728.zip
34ccc1a4e46d4fe0b7ad514abee42c48e3743d8b09708289e7e4ce58bc48ef46  seed3/checkpoints/step_3850240.zip
0609e1be84890168b7e059e95fd59da17a7c3f02b9ee314214c4120aff1f83da  seed3/checkpoints/step_385024.zip
92c7ae1fdc91e7d490f682b0c35665ccf265a81f0ff3b043d4331feb289bf2a2  seed3/checkpoints/step_4042752.zip
1c5499faba02e89691bd77608b686275bf63ab41034166067421853768aace0b  seed3/checkpoints/step_4235264.zip
d8d7991652df07e4c07030ae3892aea4d4d15f2a1acd0282f82ea2dd1630168b  seed3/checkpoints/step_577536.zip
cbb035e702b78d0783b0b59f3469df5d3defdf4b6685d7364e6b47e08ddfd341  seed3/checkpoints/step_770048.zip
33812347f1534e41850e136c5bd321e958a7a1b3980b89423c676aab3358ac57  seed3/checkpoints/step_962560.zip
530566b95329f3533a2d5f9cfb01dd26cc73342b0b0796c7f281952f754d610b  seed3/config.json
bf726ad3bd4507596ca6df6199389be1e4af7fcb6cdea03808097f1439036100  seed3/done.json
f67b8ef51036216ce0463ca577ca3e2ef59a11c1c45ae9ea02d1a7441b9f8041  seed3/eval.csv
083dae6689f75ed282cdac58bdbf9f3a17e709b09f5644d37ce0b159b1cba4c5  seed3/final_eval.csv
7e5ff3686fb30eedfcadb948c24f965d25b20871c28424deed548febabaf23c4  seed3/ppo.csv
```

## 2. The rename

The folder is moved, and in each seed's `config.json` only the line `"id": "L",` of the
`config` block is changed to `"id": "L1",`. The other 104 files have the same sha256 before and
after; the four `config.json` files differ, and with the id set back to L each gives its sha256
from before again, so the id line is the only change.

```
$ mv data/experiments/L data/experiments/L1

$ for k in 0 1 2 3; do sed -i "0,/^    \"id\": \"L\",\$/s//    \"id\": \"L1\",/" data/experiments/L1/seed$k/config.json; done

$ for k in 0 1 2 3; do python3 -c "import json,sys; print(sys.argv[1], json.load(open(sys.argv[1]))[\"config\"][\"id\"])" data/experiments/L1/seed$k/config.json; done
data/experiments/L1/seed0/config.json L1
data/experiments/L1/seed1/config.json L1
data/experiments/L1/seed2/config.json L1
data/experiments/L1/seed3/config.json L1

$ ls -d data/experiments/L data/experiments/L1 data/experiments/L1/seed* 2>&1 || true
ls: cannot access 'data/experiments/L': No such file or directory
data/experiments/L1
data/experiments/L1/seed0
data/experiments/L1/seed1
data/experiments/L1/seed2
data/experiments/L1/seed3

$ (cd data/experiments/L1 && find seed0 seed1 seed2 seed3 -type f | sort | xargs sha256sum) > $S/sha_after.txt; wc -l < $S/sha_after.txt
108

$ diff $S/sha_before.txt $S/sha_after.txt | grep "^[<>]" | sed "s/  / /" || true
< 6972990905ee299e005a66cfe2f6e9f095dbbac45a51cee3af60b64f11911954 seed0/config.json
> d08f398e2a432206da14df181001f8241b327f2cce2e443eebca786c41bda2ab seed0/config.json
< b872424a19510ba55dd475d1103043a52a87fbd6fd50ee13d9db8353c6fb737c seed1/config.json
> 27a4d0f919313d179079ad9e3fa5c30a55363bd903f780a9eea77bcecdebea58 seed1/config.json
< e3de5ce9fb44460228dc3d5b0a77e494dbe1e70afe6d8ffaaebebb0d9d118aa2 seed2/config.json
> 2b22d5e11f39817dc048b9e812fd69d148cf9b91720e36efe34b388a032a4039 seed2/config.json
< 530566b95329f3533a2d5f9cfb01dd26cc73342b0b0796c7f281952f754d610b seed3/config.json
> 11e21641b6edaebe0ccfbd1490603b3e19873c16dc9465dcf908069f0f7bdd49 seed3/config.json

$ diff <(grep -v "/config.json$" $S/sha_before.txt) <(grep -v "/config.json$" $S/sha_after.txt) && echo "all 104 other files: same sha256"
all 104 other files: same sha256

$ grep -v "/config.json$" $S/sha_after.txt | wc -l
104

$ for k in 0 1 2 3; do sed "0,/^    \"id\": \"L1\",\$/s//    \"id\": \"L\",/" data/experiments/L1/seed$k/config.json | sha256sum | sed "s|-|seed$k/config.json with the id set back to L|"; done
6972990905ee299e005a66cfe2f6e9f095dbbac45a51cee3af60b64f11911954  seed0/config.json with the id set back to L
b872424a19510ba55dd475d1103043a52a87fbd6fd50ee13d9db8353c6fb737c  seed1/config.json with the id set back to L
e3de5ce9fb44460228dc3d5b0a77e494dbe1e70afe6d8ffaaebebb0d9d118aa2  seed2/config.json with the id set back to L
530566b95329f3533a2d5f9cfb01dd26cc73342b0b0796c7f281952f754d610b  seed3/config.json with the id set back to L

$ uv run python -c "
import json
from quack_rl.rl.experiment import load_config
from quack_rl.rl.ppo_run import _resume_problems
config = load_config(\"experiments/L1.json\")
for k in range(4):
    stored = json.load(open(f\"data/experiments/L1/seed{k}/config.json\"))
    print(k, stored[\"config\"][\"id\"], _resume_problems(stored, config, stored[\"seed\"], stored[\"steps\"]))
"
0 L1 []
1 L1 []
2 L1 []
3 L1 []

```

The resume check above: `_resume_problems` with `load_config("experiments/L1.json")` and the
stored seed and steps of each renamed seed folder returns `[]`.

## 3. The agents

The four agents `long-s11-seed<k>` are removed and saved again from the renamed folders as
`l1-seed<k>` with `scripts/save_run_agent.py` (the final checkpoint, 4,235,264); their
`weights_sha256` are the ones of `long-s11-seed<k>` in part 1. `ppo` is saved from
`data/experiments/L1/seed1`: seed 1 has the highest recomputed final score (0.7117; part 6 of
`docs/analysis/2026-11-screening.md`), and `ppo`'s `weights_sha256` equals that of `l1-seed1`.
`ppo-online/agent.json` has the same sha256 as in part 1. `list_opponents` (the web app's list)
shows `agent:ppo`, `agent:l1-seed0` ... `agent:l1-seed3` and `agent:ppo-online`, and no
`long-s11` agent.

```
$ rm -r data/agents/long-s11-seed0 data/agents/long-s11-seed1 data/agents/long-s11-seed2 data/agents/long-s11-seed3

$ uv run --group rl python scripts/save_run_agent.py data/experiments/L1/seed0 --agent-name l1-seed0 --agents-root data/agents
agent saved in data/agents/l1-seed0 (seat agent:l1-seed0) from data/experiments/L1/seed0/checkpoints/step_4235264.zip

$ uv run --group rl python scripts/save_run_agent.py data/experiments/L1/seed1 --agent-name l1-seed1 --agents-root data/agents
agent saved in data/agents/l1-seed1 (seat agent:l1-seed1) from data/experiments/L1/seed1/checkpoints/step_4235264.zip

$ uv run --group rl python scripts/save_run_agent.py data/experiments/L1/seed2 --agent-name l1-seed2 --agents-root data/agents
agent saved in data/agents/l1-seed2 (seat agent:l1-seed2) from data/experiments/L1/seed2/checkpoints/step_4235264.zip

$ uv run --group rl python scripts/save_run_agent.py data/experiments/L1/seed3 --agent-name l1-seed3 --agents-root data/agents
agent saved in data/agents/l1-seed3 (seat agent:l1-seed3) from data/experiments/L1/seed3/checkpoints/step_4235264.zip

$ uv run --group rl python scripts/save_run_agent.py data/experiments/L1/seed1 --agent-name ppo --agents-root data/agents
agent saved in data/agents/ppo (seat agent:ppo) from data/experiments/L1/seed1/checkpoints/step_4235264.zip

$ ls data/agents
bc
cql
l1-seed0
l1-seed1
l1-seed2
l1-seed3
planner
ppo
ppo-online
selfplay

$ for a in l1-seed0 l1-seed1 l1-seed2 l1-seed3 ppo; do python3 -c "import json,sys; m=json.load(open(f\"data/agents/{sys.argv[1]}/agent.json\")); print(sys.argv[1], m[\"weights_sha256\"], m[\"settings\"][\"run_dir\"], m[\"settings\"][\"checkpoint_step\"], m[\"settings\"][\"config\"][\"id\"])" $a; done
l1-seed0 2b82e4210ec054d6563a9d1fab579e0863e08614ae5005ca75356a4edf06aa14 data/experiments/L1/seed0 4235264 L1
l1-seed1 50a3005d3658eaf698c7dd66c00945f585a2e2d3d79a05f884235f2def2a0859 data/experiments/L1/seed1 4235264 L1
l1-seed2 4afa6deacfe81a857d9d90df8afe7cd4d8b081d7a2d387304ea1c10259bd21bf data/experiments/L1/seed2 4235264 L1
l1-seed3 1c5499faba02e89691bd77608b686275bf63ab41034166067421853768aace0b data/experiments/L1/seed3 4235264 L1
ppo 50a3005d3658eaf698c7dd66c00945f585a2e2d3d79a05f884235f2def2a0859 data/experiments/L1/seed1 4235264 L1

$ sha256sum data/agents/ppo/model.zip data/agents/l1-seed1/model.zip data/experiments/L1/seed1/checkpoints/step_4235264.zip
50a3005d3658eaf698c7dd66c00945f585a2e2d3d79a05f884235f2def2a0859  data/agents/ppo/model.zip
50a3005d3658eaf698c7dd66c00945f585a2e2d3d79a05f884235f2def2a0859  data/agents/l1-seed1/model.zip
50a3005d3658eaf698c7dd66c00945f585a2e2d3d79a05f884235f2def2a0859  data/experiments/L1/seed1/checkpoints/step_4235264.zip

$ sha256sum data/agents/ppo-online/agent.json
4abfc761ad24dfaa7ff09a9a8a7d46e40090fd1cae31f82e7ddbceec46ab14dd  data/agents/ppo-online/agent.json

$ uv run --group web python -c "
from quack_rl.rules import load_ruleset
from quack_rl.rl.agents import AGENTS_ROOT
from quack_rl.web.app import RULES, list_opponents
for o in list_opponents(load_ruleset(RULES), AGENTS_ROOT):
    print(o.spec, o.label, o.kind)
"
bot:topchip-draw20-pts6 Top chip (draw 20 %, points from round 6) bot
bot:spendmost-draw20-pts6 Spend most (draw 20 %, points from round 6) bot
bot:blackpurple-draw20-pts6 Black, then purple (draw 20 %, points from round 6) bot
agent:bc bc (bc) bc
agent:cql cql (cql) cql
agent:l1-seed0 l1-seed0 (ppo) ppo
agent:l1-seed1 l1-seed1 (ppo) ppo
agent:l1-seed2 l1-seed2 (ppo) ppo
agent:l1-seed3 l1-seed3 (ppo) ppo
agent:planner planner (planner) planner
agent:ppo ppo (ppo) ppo
agent:ppo-online ppo-online (ppo) ppo
agent:selfplay selfplay (ppo) ppo

```
