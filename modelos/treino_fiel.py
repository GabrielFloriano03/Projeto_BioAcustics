"""
Treino fiel ao protocolo de Guimaraes & Falk.

Duas correcoes sobre o run_model_training do framework:

1. COSINE SCHEDULE COM WARMUP LINEAR DE 5 EPOCAS
   O framework treina com taxa de aprendizado constante. O relatorio especifica
   "cosine schedule with 5-epoch linear warmup, peak learning rate 1e-3".
   Sem o decaimento, as epocas finais ficam instaveis: foi o que observamos em
   S1/S2/S3, com perda de validacao subindo e acuracia oscilando varios pontos
   entre epocas vizinhas.

2. EXPORTACAO DO MELHOR CHECKPOINT
   O framework salva o modelo da ULTIMA epoca. O relatorio usa "best accuracy
   checkpoint". Num modelo que sobreajusta, a diferenca e grande: medimos 8,0 pp
   entre melhor e ultima epoca no S2, suficiente para inverter a conclusao.

Nao modifica o framework: o runner reassocia o nome
pipeline_pytorch.model_training.run_model_training antes de executar o pipeline.
"""
import copy
import math
from pathlib import Path

import numpy as np
import torch
import yaml


WARMUP_EPOCHS = 5


def fazer_scheduler(optimizer, total_epochs, warmup=WARMUP_EPOCHS):
  """
  Warmup linear nas primeiras `warmup` epocas, depois decaimento cosseno ate 0.
  O pico e a propria lr do otimizador (1e-3 no config).
  """
  def lr_lambda(epoch):
    if epoch < warmup:
      return float(epoch + 1) / float(max(1, warmup))
    progresso = float(epoch - warmup) / float(max(1, total_epochs - warmup))
    return 0.5 * (1.0 + math.cos(math.pi * min(1.0, progresso)))

  return torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda)


def run_model_training(cfg, model, dataloader_train, dataloader_validation, label_dict):
  """
  Substitui pipeline_pytorch.model_training.run_model_training.
  Mesma assinatura e mesmo formato de log, para os parsers continuarem valendo.
  """
  total_epochs = cfg['model_training']['num_epochs']

  print("\nTrain model on device: {}...".format(model.get_device_full_str()))
  print("Scheduler: cosine com warmup linear de {} epocas".format(WARMUP_EPOCHS))
  print("Checkpoint: melhor acuracia de validacao\n")

  scheduler = fazer_scheduler(model.optimizer, total_epochs)

  melhor_acc = -1.0
  melhor_epoca = -1
  melhor_estado = None

  for epoch in range(total_epochs):

    model.set_model_to_training_mode()
    epoch_train_loss = []
    epoch_validation_loss = []

    for data in dataloader_train:
      epoch_train_loss.append(model.train_step(data))

    model.set_model_to_evaluation_mode()
    y_targets = np.empty(shape=0, dtype=np.int8)
    y_predictions = np.empty(shape=0, dtype=np.int8)

    for data in dataloader_validation:
      y_pred, loss = model.validation_step(data)
      y_pred = np.argmax(y_pred, axis=-1)
      y_targets = np.append(y_targets, data[1].numpy().astype(np.int8))
      y_predictions = np.append(y_predictions, y_pred.astype(np.int8))
      epoch_validation_loss.append(loss)

    acc = float(np.mean(y_targets == y_predictions))
    lr_atual = model.optimizer.param_groups[0]['lr']

    # mesmo formato do framework, com lr acrescentada no fim
    print("Epoch {:03} - train loss: {:.4f}, val: [loss: {:.4f}, acc: {:.4f}] lr: {:.6f}".format(
        epoch + 1, np.mean(epoch_train_loss), np.mean(epoch_validation_loss), acc, lr_atual))

    if acc > melhor_acc:
      melhor_acc = acc
      melhor_epoca = epoch + 1
      melhor_estado = copy.deepcopy(
          {k: v.detach().cpu().clone() for k, v in model.state_dict().items()})

    scheduler.step()

  print("Training of model finished!")

  if melhor_estado is not None:
    print("Restaurando melhor checkpoint: epoca {:03} com acuracia {:.4f}".format(
        melhor_epoca, melhor_acc))
    model.load_state_dict(melhor_estado)
    model.to(model.device)
  else:
    print("Nenhum checkpoint melhor registrado; mantendo a ultima epoca.")

  model.save(save_also_as_tflite=True)
  yaml.dump({'label_dict': label_dict},
            open(Path(model.get_save_path()) / 'label_dict.yaml', 'w'))
